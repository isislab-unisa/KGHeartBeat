import csv 
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src'))
import utils
from kg_profile import RESULTS_DIR, load_profile, normalize_kg_id
from QualityDimensions.FiveStar import from_csv as five_star_from_csv


maxInt = sys.maxsize
while True:
    # decrease the maxInt value by factor 10 
    # as long as the OverflowError occurs.
    try:
        csv.field_size_limit(maxInt)
        break
    except OverflowError:
        maxInt = int(maxInt/10)

def parse_triple_retrieval(rows):
    value = rows.get('Extra_Triple-retrieval')
    if not value or not value.strip():
        return {}
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        # Preserve unexpected legacy values without preventing the export.
        return value


def attach_accessibility_evidence(metrics, rows):
    try:
        evidence = json.loads(rows.get('Human accessibility evidence') or '{}')
    except (TypeError, ValueError):
        return
    if isinstance(evidence, dict):
        for key, observation in evidence.items():
            metric = metrics.get(key)
            if isinstance(metric, dict) and 'score' in metric and isinstance(observation, dict):
                metric['evidence'] = observation


def full_csv(results_dir=RESULTS_DIR):
    p = Path(results_dir)
    output_dir = p / 'json_files'
    output_dir.mkdir(parents=True, exist_ok=True)
    files = [file for file in p.glob('*.csv') if '_with_dimensions.csv' not in file.name]
    for file in files:
        file_name = file.stem
        filename = str(file_name)
        with file.open(encoding='utf-8') as csv_file:
            csv_reader = csv.DictReader(csv_file)
            for rows in csv_reader:

                old_analysis = False
                try:
                    rows['Availability score']
                    rows['Age of data']
                except KeyError:
                    old_analysis = True
        
                kg_id = rows['KG id']
                if kg_id == 'dbpedia_' or kg_id == 'santillanaguidedataset_':
                    continue
                kg_id = normalize_kg_id(kg_id)

                if(old_analysis == False):
                    data = {
                        "kg_id" : kg_id,
                        "kg_name" : rows['KG name'],
                        "analysis_date" : filename,
                        "Accessibility": [{"Availability" : {"sparqlEndpoint" : rows['Sparql endpoint'] , 'RDFDumpM': rows['Availability of RDF dump (metadata)'] , 'RDFDumpQ' : rows['Availability of RDF dump (query)'], 'inactiveLinks' : rows['Inactive links'], 'uriDef' : rows['URIs Deferenceability'], 'voidAvailability' : rows['Availability VoID file']}},
                                        {"Licensing" : {"licenseMetadata" : rows['License machine redeable (metadata)'],'licenseQuery' : rows['License machine redeable (query)'],'licenseHR' : rows['License human redeable']}}, 
                                        {"Interlinking" :{'degreeConnection' : rows['Degree of connection'], 'clustering' : rows['Clustering coefficient'], 'centrality' : rows['Centrality'],'sameAs' : rows['Number of samAs chains'], 'skos-mapping': rows.get('SKOS mapping properties','missing data')}}, 
                                        {"Security" : {'useHTTPS' : rows['Use HTTPS'], 'requiresAuth' : rows['Requires authentication']}}, 
                                        {"Performance" : {"minLatency" : rows['Minimum latency'], 'maxLantency' : rows['Maximum latency'], 'averageLatency' : rows['Average latency'], 'sDLatency' : rows['Standard deviation of latency'], 'minThroughput' : rows['Minimum throughput'], 'maxThrougput' : rows['Maximum throughput'], 'averageThroughput' : rows['Average throughput'], 'sDThroughput' : rows[' Standard deviation of throughput'], 'percentile25L' : rows['25th percentile latency'], 'percentile75L' : rows['75th percentile latency'], 'medianL' : rows['Median latency'], 'percentile25T' : rows['25th percentile throughput'], 'percentile75T' : rows['75th percentile throughput'], 'medianT' : rows['Median throughput']}}],
                        "Intrinsic": [{"Accuracy" : {'emptyAnn' : rows['Triples with empty annotation problem'], 'wSA' : rows['Triples with white space in annotation(at the beginning or at the end)'], 'malformedDataType' : rows['Triples with malformed data type literals problem'],'FPvalue' : rows['Functional properties with inconsistent values'], 'IFPvalue' : rows['Invalid usage of inverse-functional properties']}}, 
                                    {"Consistency" : {'deprecated' : rows['Deprecated classes/properties used'], 'disjointClasses' : rows['Entities as member of disjoint class'], 'triplesMP' : rows['Triples with misplaced property problem'], 'triplesMC' : rows['Triples with misplaced class problem'], 'oHijacking' : rows['Ontology Hijacking problem'], 'undefinedClass' : rows['Undefined class used without declaration'],'undefinedProperties' : rows['Undefined properties used without declaration']}}, 
                                    {"Conciseness" : {'exC' : rows['Extensional conciseness'], 'intC' : rows['Intensional conciseness']}}],
                        "Trust": [{"Reputation" : {'pageRank' : rows['PageRank']}}, 
                                {"Believability" : {'title' : rows['KG name'], 'description' : rows['Description'], 'URI' : rows['Dataset URL'], 'reliableProvider': rows['Is on a trusted provider list'],'trustValue' : rows['Trust value']}}, 
                                {"Verifiability" : {'vocabularies' : rows['Vocabularies'], 'authorQ' : rows['Author (query)'], 'authorM' : rows['Author (metadata)'], 'contributor' : rows['Contributor'], 'publisher' : rows['Publisher'], 'sources' : rows['Sources'],'sign' : rows['Signed']}}],
                        "Dataset dynamicity" : [{"Currency" : {'creationDate' : rows['Age of data'], 'modificationDate' : rows['Modification date'], 'percentageUpData' : rows['Percentage of data updated'], 'timePassed' : rows['Time elapsed since last modification'], 'historicalUp' : rows['Historical updates']}}, 
                                                {"Volatility" : {'frequency' : rows['Dataset update frequency']}}],
                        "Contextual": [{"Completeness" : {'numTriples' : rows[' Number of triples'], 'numTriplesL': rows['Number of triples linked'], 'interlinkingC' : rows['Interlinking completeness']}}, 
                                    {"Amount of data" : {'numTriplesM' : rows[' Number of triples (metadata)'], 'numTriplesQ' : rows['Number of triples (query)'], 'numEntities' : rows['Number of entities'], 'numProperty' : rows['Number of property'], 'entitiesRe' : rows['Number of entities counted with regex']}}],
                        "Representational" : [{"Representational-conciseness" : {'urisLenghtSA' : rows['Average length of URIs (subject)'], 'urisLenghtSSd' : rows['Standard deviation lenght URIs (subject)'], 'urisLenghtOA' : rows['Average length of URIs (object)'], 'urisLenghtOSd' : rows['Standard deviation lenght URIs (object)'], 'urisLenghtPA' : rows['Average length of URIs (predicate)'], 'urisLenghtPSd' : rows['Standard deviation lenght URIs (predicate)'], 'minLengthS' : rows['Min length URIs (subject)'], 'percentile25LengthS' : rows['25th percentile length URIs (subject)'], 'medianLengthS' : rows['Median length URIs (subject)'], 'percentile75LengthS' : rows['75th percentile length URIs (subject)'], 'maxLengthS' : rows['Max length URIs (subject)'], 'minLengthO' : rows['Min length URIs (object)'], 'percentile25LengthO' : rows['25th percentile length URIs (object)'], 'medianLengthO' : rows['Median length URIs (object)'], 'percentile75LengthO' : rows['75th percentile length URIs (object)'], 'maxLengthO' : rows['Max length URIs (object)'], 'minLengthP' : rows['Min length URIs (predicate)'], 'percentile25LengthP' : rows['25th percentile length URIs (predicate)'], 'medianLengthP' : rows['Median length URIs (predicate)'], 'percentile75LengthP' : rows['75th percentile length URIs (predicate)'], 'maxLengthP' : rows['Max length URIs (predicate)'], 'RDFStructures' : rows['Use RDF structures']}}, 
                                            {"Representational-consistency" : {'newVocab' : rows['New vocabularies defined in the dataset'], 'useNewTerms' : rows['New terms defined in the dataset']}}, 
                                            {"Understandability" : {'numLabel' : rows['Number of labels/comments present on the data'], 'percentageLabel' : rows[' Percentage of triples with labels'], 'regexUri' : rows['Regex uri'], 'vocabularies' : rows['Vocabularies'],'example' : rows['Presence of example']}}, 
                                            {"Interpretability" : {'numBN' : rows['Number of blank nodes'], 'RDFStructures' : rows['Uses RDF structures']}}, 
                                            {"Versatility" : {'languagesQ' : rows['Languages (query)'], 'languagesM' : rows['Languages (metadata)'], 'serializationFormats' : rows['Serialization formats'], 'sparqlEndpoint' : rows['SPARQL endpoint URL'], 'availabilityDownloadQ' : rows['Availability of RDF dump (query)'], 'availabilityDownloadM' : rows['Availability of RDF dump (metadata)']}}],
                        "Score": {"totalScore" : rows['Score'], "normalizedScore" : rows['Normalized score'], "availabilityScoreValue": rows['Availability score'], "licensingScoreValue" : rows['Licensing score'],"interlinkingScoreValue" : rows['Interlinking score'],
                                "performanceScoreValue": rows['Performance score'],"accuracyScoreValue" : rows['Accuracy score'],"consistencyScoreValue" : rows['Consistency score'],"concisenessScoreValue" : rows['Conciseness score'],"verifiabilityScoreValue" : rows['Verifiability score'],"reputationScoreValue" : rows['Reputation score'],
                                "believabilityScoreValue" : rows['Believability score'],"currencyScoreValue" : rows['Currency score'],"volatilityScoreValue" : rows['Volatility score'],"completenessScoreValue" : rows['Completeness score'],"amountScoreValue" : rows['Amount of data score'],"repConsScoreValue" : rows['Representational-Consistency score'],
                                "repConcScoreValue" : rows['Representational-Conciseness score'],"understScoreValue" : rows['Understandability score'],"interpretabilityScoreValue" : rows['Interpretability score'],"versatilityScoreValue" : rows['Versatility score'],"securityScoreValue" : rows['Security score']},
                        "Extra": {"sparql_link" : rows['SPARQL endpoint URL'], "rdf_dump_link": rows['URL for download the dataset'], "external_links": rows['External links']},
                        "FAIRness":{
                                    'f1M' : rows.get('F1-M Unique and persistent ID', ''),
                                    'f1D' : rows.get('F1-D URIs dereferenceability', ''),
                                    'f2aM' : rows.get('F2a-M - Metadata availability via standard primary sources', ''),
                                    'f2bM' : rows.get('F2b-M Metadata availability for all the attributes covered in the FAIR score computation', ''),
                                    'f3M' : rows.get('F3-M Data referrable via a DOI', ''),
                                    'f4M' : rows.get('F4-M Metadata registered in a searchable engine', ''),
                                    'f_score' : rows.get('F score', ''),
                                    'a1D' : rows.get('A1-D Working access point(s)', ''),
                                    'a1M' : rows.get('A1-M Metadata availability via working primary sources', ''),
                                    'a1_2' : rows.get('A1.2 Authentication & HTTPS support', ''),
                                    'a2M' : rows.get('A2-M Registered in search engines', ''),
                                    'a_score' : rows.get('A score', ''),
                                    'r1_1' : rows.get('R1.1 Machine- or human-readable license retrievable via any primary source', ''),
                                    'r1_2' : rows.get('R1.2 Publisher information such as authors-contributors-publishers and sources', ''),
                                    'r1_3D' : rows.get('R1.3-D Data organized in a standardized way', ''),
                                    'r1_3M' : rows.get('R1.3-M Metadata are described with VoID/DCAT predicates', ''),
                                    'r_score' : rows.get('R score', ''),
                                    'i1D' : rows.get('I1-D Standard & open representation format', ''),
                                    'i1M' : rows.get('I1-M Metadata are described with VoID/DCAT predicates', ''),
                                    'i2' : rows.get('I2 Use of FAIR vocabularies', ''),
                                    'i3D' : rows.get('I3-D Degree of connection', ''),
                                    'i_score' : rows.get('I score', ''),
                                    'fair_score' : rows.get('FAIR score', ''),
                        },
                        'Human_accessibility': {
                            'image_metadata': utils.parse_score_details(rows.get('Image Metadata', '')),
                            'image' :  utils.parse_score_details(rows.get('Image', '')),
                            'audio_metadata' : utils.parse_score_details(rows.get('Audio metadata', '')),
                            'audio' : utils.parse_score_details(rows.get('Audio', '')),
                            'video_metadata' : utils.parse_score_details(rows.get('Video metadata', '')),
                            'video' : utils.parse_score_details(rows.get('Video', '')),
                            'metadata_language' : utils.parse_score_details(rows.get('Metadata Lang', '')),
                            'data_language' : utils.parse_score_details(rows.get('Data Lang', '')),
                            'labels' : utils.parse_score_details(rows.get('Labels', '')),
                            'examples' : utils.parse_score_details(rows.get('Examples', '')),
                            'description_readability' : utils.parse_score_details(rows.get('Description Readability', '')),
                            'contact_person' : utils.parse_score_details(rows.get('Contact person', '')),
                            'dump_size' : utils.parse_score_details(rows.get('Dump size', '')),
                            'auth' : utils.parse_score_details(rows.get('Auth', '')),
                            'dump_format' : utils.parse_score_details(rows.get('Dump format', '')),
                            'open_license' : utils.parse_score_details(rows.get('Open License', '')),
                            'alternative_access_points' : utils.parse_score_details(rows.get('Alternative access points', '')),
                            'versioning' : utils.parse_score_details(rows.get('Versioning', '')),
                            'robots_txt' : utils.parse_score_details(rows.get('robots_txt', '')),
                            'webpage_broken_links' : utils.parse_score_details(rows.get('Webpage broken link', '')),
                            'broken_metadata_link_rate' : utils.parse_score_details(rows.get('Broken metadata link rate', '')),
                            'canonical_id' : utils.parse_score_details(rows.get('Canonical ID', '')),
                            'alt' : utils.parse_score_details(rows.get('Alt', '')),
                            'audio_description' : utils.parse_score_details(rows.get('Audio description', '')),
                            'video_description' : utils.parse_score_details(rows.get('Video description', '')),
                            'signLang_video' : utils.parse_score_details(rows.get('signLang_video', '')),
                            'signLang_audio' : utils.parse_score_details(rows.get('signLang_audio', '')),
                            'captions_video': utils.parse_score_details(rows.get('captions_video', '')),
                            'captions_audio' : utils.parse_score_details(rows.get('captions_audio', '')),
                            'transcript_video' : utils.parse_score_details(rows.get('transcript_video', '')),
                            'transcript_audio' : utils.parse_score_details(rows.get('transcript_audio', '')),
                            'perceivable_score' : rows.get('Perceivable score', ''),
                            'operable_score' : rows.get('Operable score', ''),
                            'understandable_score' : rows.get('Understandable score', ''),
                            'robust_score' : rows.get('Robust score', ''),
                            'accessibility_for_visual_imp_score' : rows.get('Accessibility for visually impaired score', ''),
                            'accessibility_for_def_hearing_imp_score' : rows.get('Accessibility for deaf and hearing score', ''),
                            'human_acc_score_no_special' : rows.get('Human-centered accessibility overall score (no special needs)', ''),
                            'human_acc_score_with_special' : rows.get('Human-centered accessibility overall score (with special needs)', ''),
                            'human_acc_score_only_special' : rows.get('Human-centered accessibility overall score (only special needs)', ''),
                            'overall_score_accessibility' : rows.get('Overall accessibility score', ''),
                        }
                    }
                else:
                    data = {
                        "kg_id" : kg_id,
                        "kg_name" : rows['KG name'],
                        "analysis_date" : filename,
                        "Accessibility": [{"Availability" : {"sparqlEndpoint" : rows['Sparql endpoint'] , 'RDFDumpM': rows['Availability of RDF dump (metadata)'] , 'RDFDumpQ' : rows['Availability of RDF dump (query)'], 'inactiveLinks' : rows['Inactive links'], 'uriDef' : rows['URIs Deferenceability'], 'voidAvailability' : rows['Availability VoID file']}},
                                        {"Licensing" : {"licenseMetadata" : rows['License machine redeable (metadata)'],'licenseQuery' : rows['License machine redeable (query)'],'licenseHR' : rows['License human redeable']}}, 
                                        {"Interlinking" :{'degreeConnection' : rows['Degree of connection'], 'clustering' : rows['Clustering coefficient'], 'centrality' : rows['Centrality'],'sameAs' : rows['Number of samAs chains'], 'skos-mapping': rows.get('SKOS mapping properties','missing data')}}, 
                                        {"Security" : {'useHTTPS' : rows['Use HTTPS'], 'requiresAuth' : rows['Requires authentication']}}, 
                                        {"Performance" : {"minLatency" : rows['Minimum latency'], 'maxLantency' : rows['Maximum latency'], 'averageLatency' : rows['Average latency'], 'sDLatency' : rows['Standard deviation of latency'], 'minThroughput' : rows['Minimum throughput'], 'maxThrougput' : rows['Maximum throughput'], 'averageThroughput' : rows['Average throughput'], 'sDThroughput' : rows[' Standard deviation of throughput'], 'percentile25L' : rows['25th percentile latency'], 'percentile75L' : rows['75th percentile latency'], 'medianL' : rows['Median latency'], 'percentile25T' : rows['25th percentile throughput'], 'percentile75T' : rows['75th percentile throughput'], 'medianT' : rows['Median throughput']}}],
                        "Intrinsic": [{"Accuracy" : {'emptyAnn' : rows['Triples with empty annotation problem'], 'wSA' : rows['Triples with white space in annotation(at the beginning or at the end)'], 'malformedDataType' : rows['Triples with malformed data type literals problem'],'FPvalue' : rows['Functional properties with inconsistent values'], 'IFPvalue' : rows['Invalid usage of inverse-functional properties']}}, 
                                    {"Consistency" : {'deprecated' : rows['Deprecated classes/properties used'], 'disjointClasses' : rows['Entities as member of disjoint class'], 'triplesMP' : rows['Triples with misplaced property problem'], 'triplesMC' : rows['Triples with misplaced class problem'], 'oHijacking' : rows['Ontology Hijacking problem'], 'undefinedClass' : rows['Undefined class used without declaration'],'undefinedProperties' : rows['Undefined properties used without declaration']}}, 
                                    {"Conciseness" : {'exC' : rows['Extensional conciseness'], 'intC' : rows['Intensional conciseness']}}],
                        "Trust": [{"Reputation" : {'pageRank' : rows['PageRank']}}, 
                                {"Believability" : {'title' : rows['KG name'], 'description' : rows['Description'], 'URI' : rows['Dataset URL'], 'reliableProvider': rows['Is on a trusted provider list'],'trustValue' : rows['Trust value']}}, 
                                {"Verifiability" : {'vocabularies' : rows['Vocabularies'], 'authorQ' : rows['Author (query)'], 'authorM' : rows['Author (metadata)'], 'contributor' : rows['Contributor'], 'publisher' : rows['Publisher'], 'sources' : rows['Sources'],'sign' : rows['Signed']}}],
                        "Dataset dynamicity" : [{"Currency" : {'creationDate' : rows.get('Creation date','-'), 'modificationDate' : rows['Modification date'], 'percentageUpData' : rows['Percentage of data updated'], 'timePassed' : rows['Time elapsed since last modification'], 'historicalUp' : rows['Historical updates']}}, 
                                                {"Volatility" : {'frequency' : rows['Dataset update frequency']}}],
                        "Contextual": [{"Completeness" : {'numTriples' : rows[' Number of triples'], 'numTriplesL': rows['Number of triples linked'], 'interlinkingC' : rows['Interlinking completeness']}}, 
                                    {"Amount of data" : {'numTriplesM' : rows[' Number of triples (metadata)'], 'numTriplesQ' : rows['Number of triples (query)'], 'numEntities' : rows['Number of entities'], 'numProperty' : rows['Number of property'], 'entitiesRe' : rows['Number of entities counted with regex']}}],
                        "Representational" : [{"Representational-conciseness" : {'urisLenghtSA' : rows['Average length of URIs (subject)'], 'urisLenghtSSd' : rows['Standard deviation lenght URIs (subject)'], 'urisLenghtOA' : rows['Average length of URIs (object)'], 'urisLenghtOSd' : rows['Standard deviation lenght URIs (object)'], 'urisLenghtPA' : rows['Average length of URIs (predicate)'], 'urisLenghtPSd' : rows['Standard deviation lenght URIs (predicate)'], 'minLengthS' : rows['Min length URIs (subject)'], 'percentile25LengthS' : rows['25th percentile length URIs (subject)'], 'medianLengthS' : rows['Median length URIs (subject)'], 'percentile75LengthS' : rows['75th percentile length URIs (subject)'], 'maxLengthS' : rows['Max length URIs (subject)'], 'minLengthO' : rows['Min length URIs (object)'], 'percentile25LengthO' : rows['25th percentile length URIs (object)'], 'medianLengthO' : rows['Median length URIs (object)'], 'percentile75LengthO' : rows['75th percentile length URIs (object)'], 'maxLengthO' : rows['Max length URIs (object)'], 'minLengthP' : rows['Min length URIs (predicate)'], 'percentile25LengthP' : rows['25th percentile length URIs (predicate)'], 'medianLengthP' : rows['Median length URIs (predicate)'], 'percentile75LengthP' : rows['75th percentile length URIs (predicate)'], 'maxLengthP' : rows['Max length URIs (predicate)'], 'RDFStructures' : rows['Use RDF structures']}}, 
                                            {"Representational-consistency" : {'newVocab' : rows['New vocabularies defined in the dataset'], 'useNewTerms' : rows['New terms defined in the dataset']}}, 
                                            {"Understandability" : {'numLabel' : rows['Number of labels/comments present on the data'], 'percentageLabel' : rows[' Percentage of triples with labels'], 'regexUri' : rows['Regex uri'], 'vocabularies' : rows['Vocabularies'],'example' : rows['Presence of example']}}, 
                                            {"Interpretability" : {'numBN' : rows['Number of blank nodes'], 'RDFStructures' : rows['Uses RDF structures']}}, 
                                            {"Versatility" : {'languagesQ' : rows['Languages (query)'], 'languagesM' : rows['Languages (metadata)'], 'serializationFormats' : rows['Serialization formats'], 'sparqlEndpoint' : rows['SPARQL endpoint URL'], 'availabilityDownloadQ' : rows['Availability of RDF dump (query)'], 'availabilityDownloadM' : rows['Availability of RDF dump (metadata)']}}],
                        "Score": {"totalScore" : rows['Score']},
                        "Extra": {"sparql_link" : rows['SPARQL endpoint URL'], "rdf_dump_link": rows['URL for download the dataset'], "external_links": rows['External links']},
                        "FAIRness":{
                                    'f1M' : rows.get('F1-M Unique and persistent ID', ''),
                                    'f1D' : rows.get('F1-D URIs dereferenceability', ''),
                                    'f2aM' : rows.get('F2a-M - Metadata availability via standard primary sources', ''),
                                    'f2bM' : rows.get('F2b-M Metadata availability for all the attributes covered in the FAIR score computation', ''),
                                    'f3M' : rows.get('F3-M Data referrable via a DOI', ''),
                                    'f4M' : rows.get('F4-M Metadata registered in a searchable engine', ''),
                                    'f_score' : rows.get('F score', ''),
                                    'a1D' : rows.get('A1-D Working access point(s)', ''),
                                    'a1M' : rows.get('A1-M Metadata availability via working primary sources', ''),
                                    'a1_2' : rows.get('A1.2 Authentication & HTTPS support', ''),
                                    'a2M' : rows.get('A2-M Registered in search engines', ''),
                                    'a_score' : rows.get('A score', ''),
                                    'r1_1' : rows.get('R1.1 Machine- or human-readable license retrievable via any primary source', ''),
                                    'r1_2' : rows.get('R1.2 Publisher information such as authors-contributors-publishers and sources', ''),
                                    'r1_3D' : rows.get('R1.3-D Data organized in a standardized way', ''),
                                    'r1_3M' : rows.get('R1.3-M Metadata are described with VoID/DCAT predicates', ''),
                                    'r_score' : rows.get('R score', ''),
                                    'i1D' : rows.get('I1-D Standard & open representation format', ''),
                                    'i1M' : rows.get('I1-M Metadata are described with VoID/DCAT predicates', ''),
                                    'i2' : rows.get('I2 Use of FAIR vocabularies', ''),
                                    'i3D' : rows.get('I3-D Degree of connection', ''),
                                    'i_score' : rows.get('I score', ''),
                                    'fair_score' : rows.get('FAIR score', ''),
                        },
                        'Human_accessibility': {
                            'image_metadata': utils.parse_score_details(rows.get('Image Metadata', '')),
                            'image' :  utils.parse_score_details(rows.get('Image', '')),
                            'audio_metadata' : utils.parse_score_details(rows.get('Audio metadata', '')),
                            'audio' : utils.parse_score_details(rows.get('Audio', '')),
                            'video_metadata' : utils.parse_score_details(rows.get('Video metadata', '')),
                            'video' : utils.parse_score_details(rows.get('Video', '')),
                            'metadata_language' : utils.parse_score_details(rows.get('Metadata Lang', '')),
                            'data_language' : utils.parse_score_details(rows.get('Data Lang', '')),
                            'labels' : utils.parse_score_details(rows.get('Labels', '')),
                            'examples' : utils.parse_score_details(rows.get('Examples', '')),
                            'description_readability' : utils.parse_score_details(rows.get('Description Readability', '')),
                            'contact_person' : utils.parse_score_details(rows.get('Contact person', '')),
                            'dump_size' : utils.parse_score_details(rows.get('Dump size', '')),
                            'auth' : utils.parse_score_details(rows.get('Auth', '')),
                            'dump_format' : utils.parse_score_details(rows.get('Dump format', '')),
                            'open_license' : utils.parse_score_details(rows.get('Open License', '')),
                            'alternative_access_points' : utils.parse_score_details(rows.get('Alternative access points', '')),
                            'versioning' : utils.parse_score_details(rows.get('Versioning', '')),
                            'robots_txt' : utils.parse_score_details(rows.get('robots_txt', '')),
                            'webpage_broken_links' : utils.parse_score_details(rows.get('Webpage broken link', '')),
                            'broken_metadata_link_rate' : utils.parse_score_details(rows.get('Broken metadata link rate', '')),
                            'canonical_id' : utils.parse_score_details(rows.get('Canonical ID', '')),
                            'alt' : utils.parse_score_details(rows.get('Alt', '')),
                            'audio_description' : utils.parse_score_details(rows.get('Audio description', '')),
                            'video_description' : utils.parse_score_details(rows.get('Video description', '')),
                            'signLang_video' : utils.parse_score_details(rows.get('signLang_video', '')),
                            'signLang_audio' : utils.parse_score_details(rows.get('signLang_audio', '')),
                            'captions_video': utils.parse_score_details(rows.get('captions_video', '')),
                            'captions_audio' : utils.parse_score_details(rows.get('captions_audio', '')),
                            'transcript_video' : utils.parse_score_details(rows.get('transcript_video', '')),
                            'transcript_audio' : utils.parse_score_details(rows.get('transcript_audio', '')),
                            'perceivable_score' : rows.get('Perceivable score', ''),
                            'operable_score' : rows.get('Operable score', ''),
                            'understandable_score' : rows.get('Understandable score', ''),
                            'robust_score' : rows.get('Robust score', ''),
                            'accessibility_for_visual_imp_score' : rows.get('Accessibility for visually impaired score', ''),
                            'accessibility_for_def_hearing_imp_score' : rows.get('Accessibility for deaf and hearing score', ''),
                            'human_acc_score_no_special' : rows.get('Human-centered accessibility overall score (no special needs)', ''),
                            'human_acc_score_with_special' : rows.get('Human-centered accessibility overall score (with special needs)', ''),
                            'human_acc_score_only_special' : rows.get('Human-centered accessibility overall score (only special needs)', ''),
                            'overall_score_accessibility' : rows.get('Overall accessibility score', ''),
                        }
                    }

                attach_accessibility_evidence(data['Human_accessibility'], rows)
                data['Extra']['triple_retrieval'] = parse_triple_retrieval(rows)
                data['FiveStar'] = five_star_from_csv(rows)
                with (output_dir / (kg_id + ' ' + filename + '.json')).open('w',encoding='utf-8') as jsonFile:
                    jsonFile.write(json.dumps(data, indent=4))

    update_profiles(p)

def splitted_csv(results_dir=RESULTS_DIR):
    results_dir = Path(results_dir)
    p = results_dir / 'splitted'
    output_dir = results_dir / 'json_files'
    output_dir.mkdir(parents=True, exist_ok=True)
    files = list(p.glob('*.csv'))
    for file in files:
        file_name = file.stem
        filename = str(file_name)
        with file.open(encoding='utf-8') as csv_file:
            csv_reader = csv.DictReader(csv_file)
            for rows in csv_reader:
                kg_id = filename
                if kg_id == 'dbpedia_' or kg_id == 'santillanaguidedataset_':
                    continue
                try: 
                    data = {
                        "kg_id" : kg_id,
                        "kg_name" : rows['KG name'],
                        "analysis_date" : rows['Date'],
                        "Accessibility": [{"Availability" : {"sparqlEndpoint" : rows['SPARQL endpoint'] , 'RDFDumpM': rows['RDF dump'], 'inactiveLinks' : rows['Inactive links']}},
                                        {"Licensing" : {"licenseMetadata" : rows['License Machine-Redeable'],"licenseQuery" : rows['License MR'],'licenseHR' : rows['License Human-Redeable']}}, 
                                        {"Interlinking" :{'degreeConnection' : rows['Degree of connection'], 'clustering' : rows['Clustring coefficient'], 'centrality' : rows['Centrality'],'sameAs' : rows['Number of sameAs chains']}}, 
                                        {"Security" : {'useHTTPS' : rows['Use HTTPS'], 'requiresAuth' : rows['Requires auth']}}, 
                                        {"Performance" : {"minLatency" : rows['Min latency'], 'maxLantency' : rows['Max latency'], 'minThroughput' : rows['Min TP'], 'maxThrougput' : rows['Max TP'], 'percentile25L' : rows['25th percentile latency'], 'percentile75L' : rows['75th percentile latency'], 'medianL' : rows['Median latency'], 'percentile25T' : rows['25th percentile TP'], 'percentile75T' : rows['75th percentile TP'], 'medianT' : rows['Median TP']}}],
                        "Intrinsic": [{"Accuracy" : {'emptyAnn' : rows['Number of void label'], 'wSA' : rows['Number of whitespace label'], 'malformedDataType' : rows['Number of malformed datatype'],'FPvalue' : rows['FP'], 'IFPvalue' : rows['IFP']}}, 
                                    {"Consistency" : {'deprecated' : rows['Deprecated class/property'], 'disjointClasses' : rows['Disjoint class'], 'triplesMP' : rows['Misplaced property'], 'triplesMC' : rows['Misplaced class'], 'oHijacking' : rows['Ontology hijacking'], 'undefinedClass' : rows['Undefined class'],'undefinedProperties' : rows['Undefined property']}}, 
                                    {"Conciseness" : {'exC' : rows['Extensional conciseness'], 'intC' : rows['Intensional conciseness']}}],
                        "Trust": [{"Reputation" : {'pageRank' : rows['PageRank']}}, 
                                {"Believability" : {'title' : rows['KG name'], 'description' : rows['Description'], 'URI' : rows['Url'], 'reliableProvider': rows['Reliable'],'trustValue' : rows['Trust value']}}, 
                                {"Verifiability" : {'vocabularies' : rows['Vocabularies'], 'authorM' : rows['Authors'], 'contributor' : rows['Contributors'], 'publisher' : rows['Publishers'], 'sources' : rows['Sources'],'sign' : rows['Signed']}}],
                        "Dataset dynamicity" : [{"Currency" : {'creationDate' : rows['Creation date'], 'modificationDate' : rows['Modification date'], 'timePassed' : rows['Time since last modification'], 'historicalUp' : rows['HistoricalUp']}}, 
                                                {"Volatility" : {'frequency' : rows['Dataset update frequency']}}],
                        "Contextual": [{"Completeness" : {'numTriples' : rows['Number of triples'], 'numTriplesL': rows['Number of triples linked'], 'interlinkingC' : rows['Interlinking completeness']}}, 
                                    {"Amount of data" : {'numTriplesM' : rows['Number of triples'], 'numEntities' : rows['Number of entities'], 'numProperty' : rows['Number of property']}}],
                        "Representational" : [{"Representational-conciseness" : {'minLengthS' : rows['Min length URIs (subject)'], 'percentile25LengthS' : rows['25th percentile length URIs (subject)'], 'medianLengthS' : rows['Median length URIs (subject)'], 'percentile75LengthS' : rows['75th percentile length URIs (subject)'], 'maxLengthS' : rows['Max length URIs (subject)'], 'minLengthO' : rows['Min length URIs (object)'], 'percentile25LengthO' : rows['25th percentile length URIs (object)'], 'medianLengthO' : rows['Median length URIs (object)'], 'percentile75LengthO' : rows['75th percentile length URIs (object)'], 'maxLengthO' : rows['Max length URIs (object)'], 'minLengthP' : rows['Min length URIs (predicate)'], 'percentile25LengthP' : rows['25th percentile length URIs (predicate)'], 'medianLengthP' : rows['Median length URIs (predicate)'], 'percentile75LengthP' : rows['75th percentile length URIs (predicate)'], 'maxLengthP' : rows['Max length URIs (predicate)'], 'RDFStructures' : rows['RDF structures']}}, 
                                            {"Representational-consistency" : {'newVocab' : rows['New vocabularies defined'], 'useNewTerms' : rows['New terms defined']}}, 
                                            {"Understandability" : {'numLabel' : rows['Number of label'], 'regexUri' : rows['Uri regex'], 'vocabularies' : rows['Vocabularies'],'example' : rows['Presence of example']}}, 
                                            {"Interpretability" : {'numBN' : rows['Number of blank nodes'], 'RDFStructures' : rows['RDF structures']}}, 
                                            {"Versatility" : {'languages_merged' : rows['Languages'],'serializationFormats' : rows['Serialization formats'], 'sparqlEndpoint' : rows['SPARQL endpoint'], 'availabilityRDFD_merged' : rows['RDF dump']}}],
                        "Score": {"totalScore" : rows['Score']},
                        "Extra":{"sparql_link" : rows['Link SPARQL endpoint'],"rdf_dump_link" : rows['Link for download the dataset']}
                    }
                    data['Extra']['triple_retrieval'] = parse_triple_retrieval(rows)
                    data['FiveStar'] = five_star_from_csv(rows)
                    with (output_dir / (kg_id + rows['Date'] + '.json')).open('w',encoding='utf-8') as jsonFile:
                        jsonFile.write(json.dumps(data, indent=4))
                except:
                    continue
    update_profiles(results_dir)


def update_profiles(results_dir=RESULTS_DIR):
    """Keep the profile on the latest exported analysis per KG, never on history."""
    results_dir = Path(results_dir)
    analyses_by_kg = {}
    for path in sorted((results_dir / 'json_files').glob('*.json')):
        with path.open(encoding='utf-8') as file:
            data = json.load(file)
        kg_id = normalize_kg_id(data['kg_id'])
        analyses_by_kg.setdefault(kg_id, []).append((data['analysis_date'], path))

    for kg_id, analyses in analyses_by_kg.items():
        # The filename breaks ties if legacy and full CSVs contain the same date.
        latest = max(analyses)
        for analysis_date, path in analyses:
            with path.open(encoding='utf-8') as file:
                data = json.load(file)
            data.pop('profile', None)
            if (analysis_date, path) == latest:
                data['profile'] = load_profile(kg_id, analysis_date, results_dir)
            with path.open('w', encoding='utf-8') as file:
                json.dump(data, file, indent=4)


if __name__ == '__main__':
    splitted_csv()
    full_csv()
