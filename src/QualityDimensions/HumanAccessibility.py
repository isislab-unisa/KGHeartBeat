"""AccessibleLOD scores and the stable KGHeartbeat reporting schema."""

from QualityDimensions.base import MISSING_VALUE
from rdf_formats import rdf_media_type
import query

METRICS = {
    'perceivable': ('image_metadata', 'image', 'audio_metadata', 'audio', 'video_metadata', 'video'),
    'understandable': ('metadata_language', 'data_language', 'human_readable_labels',
                       'examples', 'description_readability'),
    'operable': ('contact_point', 'dump_size', 'authentication', 'common_format_availability',
                 'open_license', 'alternative_access_point'),
    'robust': ('versioning', 'webpage_broken_links', 'metadata_broken_links_rate', 'canonical_id'),
    'accessibility_for_visually_impaired': ('alt_image', 'audio_descriptions'),
    'accessibility_for_deaf_hearing': ('video_descriptions', 'sign_Lang_video', 'sign_Lang_audio',
                                       'captions_video', 'captions_audio', 'transcript_video', 'transcript_audio'),
}
TOTALS = ('overall_score_no_special', 'overall_score_with_special',
          'overall_score_only_special', 'overall_score_accessibility')


def ratio(count, total, label):
    if type(total) is not int or type(count) is not int or not 0 <= count <= total:
        return MISSING_VALUE, f'Unable to measure {label}'
    return count / total if total else 0, f'{label}: {count}/{total}'


def dump_format(available, formats, urls):
    if not available:
        return 0, 'No dump provided'
    recognized = any(rdf_media_type('', fmt) for fmt in formats) or any(
        rdf_media_type(url) for url in urls)
    return (1 if recognized else 0.5), formats or urls


def media_coverage(endpoint, kind, total, evidence=None):
    if type(total) is not int or not total:
        return ratio(0, total, kind)
    count = query.accessibility_resource_count(endpoint, kind)
    if evidence is not None and type(count) is int and count >= 0:
        evidence.update(resources=count, total_resources=total)
    return ratio(count, total, f'Resources with {kind}')


def media_features(collector, endpoint, kind, total, limit, warning, observations=None):
    """Reuse the existing caption, description and sign-language detectors."""
    evidence = {}
    check = getattr(collector, f'check_{kind}_description_subtitles')
    try:
        results = check(endpoint, limit=limit, evidence=evidence)
    finally:
        # Keep observed files even if the later caption or description check fails.
        if observations is not None and 'items' in evidence:
            observations.setdefault(kind, {})['scanned_items'] = len(evidence['items'])
    items = evidence.get('items', [])
    if observations is not None and 'items' in evidence:
        for prefix, feature in [('captions', 'subtitle'), ('sign_Lang', 'sign_language')]:
            fraction = results[feature + '_ratio'][0]
            observations[prefix + '_' + kind] = {
                'matched_items': round(fraction * len(items)), 'scanned_items': len(items)}
        observations[kind + '_descriptions'] = {
            'matched_items': len(evidence['described']), 'scanned_items': len(items)}
        observations['transcript_' + kind] = {'scanned_items': len(items)}
    for key, iris, denominator, transcripts in (
        ('description_ratio', evidence.get('described', []), total, False),
        ('transcript_ratio', items, len(items), True),
    ):
        try:
            count = query.accessibility_media_count(endpoint, iris, transcripts=transcripts)
            results[key] = ratio(count, denominator, f'{kind} {key}')
            if observations is not None and 'items' in evidence and type(count) is int and count >= 0:
                if transcripts:
                    observations['transcript_' + kind]['matched_items'] = count
                else:
                    observations[kind + '_descriptions']['linked_resources'] = count
        except Exception as error:
            warning(f'{kind} {key}: {error}')
            results[key] = MISSING_VALUE, str(error)
    return results


def presence_evidence(endpoint, key, limit, warning):
    try:
        count = query.accessibility_evidence_count(endpoint, key, limit)
        if type(count) is int and count >= 0:
            return {'probe_resources': count, 'probe_limit': limit}
    except Exception as error:
        warning(f'{key} evidence: {error}')
    if key in ('image', 'audio', 'video'):
        present = query.has_media_resources(endpoint, key)
        if isinstance(present, bool):
            return {'present': present}
    return {'inconclusive': True}


class HumanAccessibility(dict):
    """JSON-compatible result preserving the existing nested dictionary API."""

    def __init__(self, groups):
        super().__init__(groups)
        scores = [self[name][name + '_score'] for name in METRICS]
        self.update(zip(TOTALS, (sum(scores[:4]), sum(scores), sum(scores[4:]), sum(scores) / 6)))

    @staticmethod
    def dimension(name, measurements):
        group = {}
        for key in METRICS[name]:
            value, details = measurements[key]
            measured = isinstance(value, (int, float)) and 0 <= value <= 1
            # Missing evidence keeps its marker and the legacy fixed-denominator score.
            group[key] = {'score': value if measured else 0, 'details': details,
                          'measurement': value if measured else MISSING_VALUE}
        group[name + '_score'] = sum(m['score'] for m in group.values()) / len(group)
        return group

    @classmethod
    def unavailable(cls):
        return cls({name: cls.dimension(name, {k: (MISSING_VALUE, 'Unavailable') for k in keys})
                    for name, keys in METRICS.items()})

    def flat(self):
        values = {key: self[name][key] for name, keys in METRICS.items() for key in keys}
        values.update({name + '_score': self[name][name + '_score'] for name in METRICS})
        values.update({key: self[key] for key in TOTALS})
        return values

    def to_document(self):
        # Keep the field names used by the historical CSV importer.
        aliases = {
            'human_readable_labels': 'labels', 'contact_point': 'contact_person',
            'authentication': 'auth', 'common_format_availability': 'dump_format',
            'alternative_access_point': 'alternative_access_points',
            'metadata_broken_links_rate': 'broken_metadata_link_rate', 'alt_image': 'alt',
            'audio_descriptions': 'audio_description', 'video_descriptions': 'video_description',
            'sign_Lang_video': 'signLang_video', 'sign_Lang_audio': 'signLang_audio',
            'accessibility_for_visually_impaired_score': 'accessibility_for_visual_imp_score',
            'accessibility_for_deaf_hearing_score': 'accessibility_for_def_hearing_imp_score',
            'overall_score_no_special': 'human_acc_score_no_special',
            'overall_score_with_special': 'human_acc_score_with_special',
            'overall_score_only_special': 'human_acc_score_only_special',
        }
        return {aliases.get(k, k): v for k, v in self.flat().items()}

    def attach_evidence(self, observations, endpoint, limit, warning):
        """Enrich finalized scores. Probe counts cannot enter score calculations."""
        probe_limit = min(limit or 100, 100)
        for name, keys in METRICS.items():
            for key in keys:
                metric = self[name][key]
                evidence = dict(observations.get(key, {}))
                if (endpoint and key in ('image', 'audio', 'video', 'human_readable_labels', 'data_language')
                        and metric['score'] == 0 and not evidence.get('resources')):
                    evidence.update(presence_evidence(endpoint, key, probe_limit, warning))
                if evidence:
                    evidence['status'] = ('unavailable' if metric['measurement'] == MISSING_VALUE else
                                          'sample' if 'sampled_total' in evidence else 'measured')
                    metric['evidence'] = evidence

    def csv_evidence(self):
        return {key: field['evidence'] for key, field in self.to_document().items()
                if isinstance(field, dict) and field.get('evidence')}

    def csv_scores(self):
        return [v['score'] if isinstance(v, dict) else v for v in self.flat().values()]


CSV_COLUMNS = ['Human-accessibility_' + key.replace('_', '-') for key in HumanAccessibility.unavailable().flat()]
