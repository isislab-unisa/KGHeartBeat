"""Run the AccessibleLOD checks independently of the 20 quality dimensions."""

import logging

from API import Aggregator
from QualityDimensions.Accessibility4All import Accessibility4All
from QualityDimensions.Accessibility4VisuallyImpaired import Accessibility4VisuallyImpaired
from QualityDimensions.DeafHearingAccessibility import DeafHearingAccessibility
from QualityDimensions.HumanAccessibility import (
    HumanAccessibility, dump_format, media_coverage, media_features,
)
from QualityDimensions.base import MISSING_VALUE
import utils
import query


class EvaluateHumanCenteredAcc:
    def __init__(self, kg_quality, context=None, triples=None, metadata=None):
        self.kg_quality = kg_quality
        self.context = context
        self.triples = triples
        extra = kg_quality.extra
        self.extra = extra
        self.triple_limit = (self.context.triple_limit if self.context else
                             getattr(extra, 'tripleRetrieval', {}).get('limit', 10000))
        endpoint = (self.context.access_url if self.context else
                    getattr(extra, 'queryEndpointUrl', extra.endpointUrl))
        self.data_available = (kg_quality.availability.sparqlEndpoint == 'Available'
                               or (getattr(extra, 'analysisSource', None) == 'rdf_dump' and bool(endpoint)))
        self.query_endpoint = endpoint if self.data_available else None
        self.accessibility4all = Accessibility4All()
        self.accessibility4visuallyimpaired = Accessibility4VisuallyImpaired()
        self.deaf_hearing_accessibility = DeafHearingAccessibility()
        self._features = {}
        self.observations = {}
        self.search_engine_metadata = metadata
        if metadata is None and extra.KGid and not context:
            self.search_engine_metadata = self._run(
                'catalogue', lambda: Aggregator.getDataPackage(extra.KGid), False)
        self.total_resources_in_kg = self._run(
            'resources', lambda: utils.run_with_timeout(query.count_res, args=(endpoint,), timeout=1800),
            False) if self.data_available else False

    def _warning(self, message):
        if self.context:
            self.context.warning('Human accessibility | ' + message)
        else:
            logging.getLogger(__name__).warning(message)

    def _run(self, key, callback, fallback):
        try:
            if self.context:
                return self.context.timed(key, 'Human accessibility', callback)
            return callback()
        except Exception as error:
            self._warning(f'{key}: {error}')
            return fallback

    def _check(self, key, function, *args, **kwargs):
        result = self._run(key, lambda: function(*args, **kwargs), None)
        if not isinstance(result, tuple) or len(result) != 2:
            return MISSING_VALUE, f'Unable to measure {key}'
        value, details = result
        if not isinstance(value, (int, float)) or not 0 <= value <= 1:
            self._warning(f'{key}: {details}')
            return MISSING_VALUE, details
        return result

    def _data_check(self, key, function, *args, **kwargs):
        if not self.data_available:
            return MISSING_VALUE, 'No queryable dataset'
        return self._check(key, function, *args, **kwargs)

    def evaluate_perceivable(self):
        args = self.query_endpoint, self.extra.urlVoid, self.extra.other_resources
        checks = {'image': self.deaf_hearing_accessibility.image_metadata,
                  'audio': self.accessibility4visuallyimpaired.audio_meta,
                  'video': self.deaf_hearing_accessibility.video_meta}
        results = {}
        for kind, check in checks.items():
            results[kind + '_metadata'] = self._check(kind + '_metadata', check, *args)
            results[kind] = self._data_check(kind, media_coverage, self.query_endpoint,
                                             kind, self.total_resources_in_kg, self.observations.setdefault(kind, {}))
        return HumanAccessibility.dimension('perceivable', results)

    def _labels(self):
        result = self._data_check('labels', self.accessibility4all.human_redeable_labels,
                                  self.query_endpoint, self.total_resources_in_kg,
                                  self.observations.setdefault('human_readable_labels', {}))
        if result[0] != MISSING_VALUE or not self.context or not isinstance(self.triples, list) or not self.triples:
            return result
        rows = self.triples[:self.triple_limit]
        subjects = {row['s']['value'] for row in rows}
        labelled = {row['s']['value'] for row in rows
                    if row['p']['value'] == 'http://www.w3.org/2000/01/rdf-schema#label'}
        self.observations['human_readable_labels'].update(
            sampled_resources=len(labelled), sampled_total=len(subjects))
        key = 'humanAccessibility.labels'
        self.context.record_fallback(key, rows, considered=len(subjects))
        coverage = self.extra.tripleRetrieval
        coverage.setdefault('query_fallbacks', {})[key] = self.context.query_fallbacks[key]
        if key not in coverage.setdefault('metrics', []):
            coverage['metrics'].append(key)
        return len(labelled) / len(subjects), f'Retrieved triples only: {len(labelled)}/{len(subjects)} subjects'

    def evaluate_understandable(self):
        checks = self.accessibility4all
        endpoint, void = self.query_endpoint, self.extra.urlVoid
        languages = self.kg_quality.versatility.languagesQ
        if self.data_available and isinstance(languages, list):
            tags = {tag.strip().lower() for tag in languages if isinstance(tag, str) and tag.strip() not in ('', '-')}
            self.observations['data_language'] = {'language_tags': len(tags)}
            data = int(bool(tags)), f'Languages available: {languages}'
        elif self.data_available and type(languages) is int and languages == 0:
            data = 0, 'No language specified'
        else:
            data = MISSING_VALUE, 'Data language unavailable'
        metadata = self._check('metadata_language', checks.metadata_lang, endpoint, void,
                               self.observations.setdefault('metadata_language', {}))
        details = self._run('language audit', lambda: checks.language_audit_details(
            self.extra.endpointUrl, data, metadata), (data[1], metadata[1]))
        return HumanAccessibility.dimension('understandable', {
            'data_language': (data[0], details[0]),
            'metadata_language': (metadata[0], details[1]),
            'human_readable_labels': self._labels(),
            'examples': self._check('examples', checks.examples, void, endpoint, self.search_engine_metadata),
            'description_readability': self._check('readability', lambda: checks.description_readability(
                endpoint, void, Aggregator.getDescription(self.search_engine_metadata))),
        })

    def evaluate_operable(self):
        checks = self.accessibility4all
        extra, kg = self.extra, self.kg_quality
        urls = extra.downloadUrl if isinstance(getattr(extra, 'downloadUrl', None), list) else []
        resources = extra.other_resources if isinstance(extra.other_resources, list) else []
        formats = [r.format for r in resources if getattr(r, 'type', None) == 'full_download'
                   and r.status == 'active' and r.format]
        if isinstance(getattr(extra, 'rdfDumpSource', None), str) and extra.rdfDumpSource:
            urls = urls + [extra.rdfDumpSource]
        available = bool(urls) or kg.availability.RDFDumpQ is True or bool(formats)
        license_value = next((v for v in (kg.licensing.licenseMetadata, kg.licensing.licenseQuery)
                              if v and v not in ('-', 'absent', ['-'])), False)
        return HumanAccessibility.dimension('operable', {
            'contact_point': self._check('contact', checks.contact_point, self.search_engine_metadata,
                                         self.query_endpoint, extra.urlVoid),
            'dump_size': self._check('dump size', checks.dump_size, extra.urlVoid, self.query_endpoint, extra.KGid),
            'authentication': self._check('authentication', checks.check_authentication, extra.endpointUrl),
            'common_format_availability': self._check('dump format', dump_format, available, formats, urls),
            'open_license': self._check('license', checks.open_license, license_value),
            'alternative_access_point': self._check('access points', checks.alternative_access_point,
                                                    extra.urlVoid, extra.endpointUrl, extra.KGid),
        })

    def evaluate_robust(self):
        checks = self.accessibility4all
        endpoint, void, metadata = self.query_endpoint, self.extra.urlVoid, self.search_engine_metadata
        return HumanAccessibility.dimension('robust', {
            'versioning': self._check('version', checks.version, void, endpoint),
            'webpage_broken_links': self._check('webpage', checks.webpage_status, metadata, endpoint, void),
            'metadata_broken_links_rate': self._check('metadata links', checks.metadata_broken_links_rate,
                                                      metadata, endpoint, void, self.extra.KGid),
            'canonical_id': self._check('canonical ID', checks.canonical_citation, void, endpoint, metadata),
        })

    def _media(self, kind):
        if kind not in self._features:
            if not self.data_available:
                self._features[kind] = {}
            else:
                self._features[kind] = self._run(kind + ' features', lambda: media_features(
                    self.deaf_hearing_accessibility, self.query_endpoint, kind,
                    self.total_resources_in_kg, self.triple_limit, self._warning, self.observations), {})
        return self._features[kind]

    def evaluate_access_4_visually_impaired(self):
        return HumanAccessibility.dimension('accessibility_for_visually_impaired', {
            'alt_image': self._data_check('alt', self.accessibility4visuallyimpaired.alt_image,
                                          self.query_endpoint, limit=self.triple_limit, observations=self.observations),
            'audio_descriptions': self._media('audio').get('description_ratio', (MISSING_VALUE, 'Unavailable')),
        })

    def evaluate_access_4_deaf_hearing(self):
        results = {}
        for kind in ('audio', 'video'):
            features = self._media(kind)
            for prefix, key in [('sign_Lang', 'sign_language'), ('captions', 'subtitle'),
                                ('transcript', 'transcript')]:
                results[prefix + '_' + kind] = features.get(key + '_ratio', (MISSING_VALUE, 'Unavailable'))
        results['video_descriptions'] = self._media('video').get('description_ratio', (MISSING_VALUE, 'Unavailable'))
        return HumanAccessibility.dimension('accessibility_for_deaf_hearing', results)

    def evaluate_all(self):
        report = HumanAccessibility({
            'perceivable': self.evaluate_perceivable(),
            'understandable': self.evaluate_understandable(),
            'operable': self.evaluate_operable(),
            'robust': self.evaluate_robust(),
            'accessibility_for_visually_impaired': self.evaluate_access_4_visually_impaired(),
            'accessibility_for_deaf_hearing': self.evaluate_access_4_deaf_hearing(),
        })
        self._attach_evidence(report)
        return report

    def _attach_evidence(self, report):
        self._run('supporting evidence', lambda: report.attach_evidence(
            self.observations, self.query_endpoint, self.triple_limit, self._warning), None)
