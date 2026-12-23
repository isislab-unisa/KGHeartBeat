from ast import Str
from importlib.metadata import requires
import itertools
from operator import truediv
import os
import threading
from pathlib import Path
from socket import timeout
import ssl
from typing import Dict
from xml.dom.minidom import Document, parseString
from xml.dom.minidom import parseString
from SPARQLWrapper import *
from SPARQLWrapper import SPARQLWrapper
import requests
import time
import mechanize
import query
from Resources import Resources
from ExternalLink import ExternalLink
import networkx as nx
import re
import shutil
from urllib.parse import urlparse
import json
import ssl
from API import Aggregator
from API.fair_vocabularies import fair_vocabularies
from collections import Counter
import re
from urllib.parse import urlparse
from nltk.tokenize import sent_tokenize, word_tokenize
import VoIDAnalyses
import re
_NETLOC_PATTERN = re.compile(r'^[\w\-\.]+(?:\:\d+)?$')
from multiprocessing import Process, Queue
import pandas as pd

_WRITE_TIME_LOCK = threading.Lock()


#PRINT THE METADATI OF A KG
def printMetadatiKG(metadct):
    for key, value in metadct.items() :
        print (key, value)

#PRINT THE KGs
def printKGs(kgs):
    print(*kgs, sep = "\n \n \n")

#PRINT KGs WITH NAME AND DESCRIPTION
def printNameKGs(kgs):
    for x in range(len(kgs)): 
        element = kgs[x]
        name = element.get('title')
        description = element.get('description')
        print('Name: %s  \nDescription: %s  \n \n' %(name, description))

def getNameKG(kg):
    name = kg.get('title')
    return name

def getIdKG(metadata):
    id = metadata.get('id')
    return id

def getResultsFromJSON(results):
    result = results.get('results')
    bindings = result.get('bindings')
    if isinstance(bindings,list):
        resultsList = []
        for i in range(len(bindings)):
            object = bindings[i].get('o')
            if isinstance(object,dict):
                value = object.get('value')
                if (not value == ''):
                    resultsList.append(value)
        return resultsList
    else:
        return False

def getResultsFromJSONo(results):
    result = results.get('results')
    bindings = result.get('bindings')
    if isinstance(bindings,list):
        resultsList = []
        for i in range(len(bindings)):
            object = bindings[i].get('o')
            if isinstance(object,dict):
                value = object.get('value')
                resultsList.append(value)
        return resultsList
    else:
        return False

def getResultsFromJSONp(results):
    result = results.get('results')
    bindings = result.get('bindings')
    if isinstance(bindings,list):
        resultsList = []
        for i in range(len(bindings)):
            object = bindings[i].get('p')
            if isinstance(object,dict):
                value = object.get('value')
                resultsList.append(value)
        return resultsList
    else:
        return False

def getResultsFromJSONs(results):
    result = results.get('results')
    bindings = result.get('bindings')
    if isinstance(bindings,list):
        resultsList = []
        for i in range(len(bindings)):
            object = bindings[i].get('s')
            if isinstance(object,dict):
                value = object.get('value')
                if (not value == ''):
                    resultsList.append(value)
        return resultsList
    else:
        return False

def getResultsFromJSONMin(results):
    result = results.get('results')
    bindings = result.get('bindings')
    if isinstance(bindings,list):
        resultsList = []
        for i in range(len(bindings)):
            object = bindings[i].get('min')
            if isinstance(object,dict):
                value = object.get('value')
                if (not value == ''):
                    resultsList.append(value)
        return resultsList
    else:
        return False

def getResultsFromJSONMax(results):
    result = results.get('results')
    bindings = result.get('bindings')
    if isinstance(bindings,list):
        resultsList = []
        for i in range(len(bindings)):
            object = bindings[i].get('max')
            if isinstance(object,dict):
                value = object.get('value')
                if (not value == ''):
                    resultsList.append(value)
        return resultsList
    else:
        return False

def getResultsFromJSONCount(results):
    result = results.get('results')
    bindings = result.get('bindings')
    if isinstance(bindings,list):
        resultsList = []
        for i in range(len(bindings)):
            object = bindings[i].get('triples')
            if isinstance(object,dict):
                value = object.get('value')
                if (not value == ''):
                    resultsList.append(value)
        return resultsList
    else:
        return False

def getResultsFromJSONCountInt(results):
    result = results.get('results')
    bindings = result.get('bindings')
    if isinstance(bindings,list):
        resultsList = []
        for i in range(len(bindings)):
            object = bindings[i].get('triples')
            if isinstance(object,dict):
                value = object.get('value')
                if (not value == ''):
                    return int(value)
                else:
                    return 'absent'
    else:
        return False

def getResultsFromJSONCountIntT(results):
    result = results.get('results')
    bindings = result.get('bindings')
    if isinstance(bindings,list):
        resultsList = []
        for i in range(len(bindings)):
            object = bindings[i].get('t')
            if isinstance(object,dict):
                value = object.get('value')
                if (not value == ''):
                    return int(value)
                else:
                    return 'absent'
    else:
        return False

def getResultsFromXML(results):
    if isinstance(results,Document): #IF RESULT IS IN XML 
        li = []
        literalList = results.getElementsByTagName('literal')
        numTags = results.getElementsByTagName("literal").length
        for i in range(numTags):
            if literalList[i].firstChild is not None:
                literal = literalList[i].firstChild.nodeValue
                li.append(literal)
        literalList = results.getElementsByTagName('uri')
        numTags = results.getElementsByTagName("uri").length
        for i in range(numTags):
            if literalList[i].firstChild is not None:
                literal = literalList[i].firstChild.nodeValue
                li.append(literal)
        return li

def getResultsFromXMLUri(results):
    if isinstance(results,Document): #IF RESULT IS IN XML 
        li = []
        literalList = results.getElementsByTagName('uri')
        numTags = results.getElementsByTagName("uri").length
        for i in range(numTags):
            if literalList[i].firstChild is not None:
                literal = literalList[i].firstChild.nodeValue
                li.append(literal)
        return li

def getResultsFromXMLCount(results):
    if isinstance(results,Document):
        numTags = results.getElementsByTagName("binding").length
        if numTags > 0:
            desc = results.getElementsByTagName("binding")[0]
            triples = desc.getElementsByTagName("literal")
            triplesValue = triples[0].firstChild.nodeValue
            return (int(triplesValue))
        else:
            return False

#GET SPARQL ENDPOINT OF A GIVEN SET OF METADATI
def getSparqlEndPoint(metadati):
    sparqlInfo = metadati.get('sparql')
    if not sparqlInfo:
        accessUrl = ''
        return accessUrl
    accessUrl = sparqlInfo.get('access_url')
    return accessUrl

def prettyPrintXML(xml):
    xml_pretty_str = xml.toprettyxml()
    print (xml_pretty_str)

def checkRedirect(url):
    if url:
        try:
            br = mechanize.Browser()   #NECESSARIO PER RISOLVERE IL PROBLEMA DI REINDIRIZZAMENTO NEL CASO L'ENDPOINT E' STATO SPOSTATO
            br.set_handle_robots(False)
            #br.addheaders = [('User-agent', 'Mozilla/5.0 (X11; U; Linux i686; en-US; rv:1.9.0.1) Gecko/2008071615 Fedora/3.0.1-1.fc9 Firefox/3.0.1')]
            response = br.open(url)
            newUrl = response.geturl()
            return newUrl
        except:   #IF THERE IS AN EXCEPTION WE RETURN IN THE CODE BECAUSE THEY ARE ALREADY MANAGED IN THE TEST OF THE SPARQ ENDPOINT
            return
    else:
        return

def getNumTriple(metadati): 
    triples = metadati.get('triples')
    try:
        triplesInt = int(triples)
    except ValueError: #IN CASE IN THE METADATA THE VALUE IS IN THE FORMAT '1.3 million'
        triplesInt = triples
    return triples

def getSource(metadata):
    source = metadata.get('website')
    return source

def checkAvailabilityResource(url):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/56.0.2924.76 Safari/537.36'}
    ssl.match_hostname = lambda cert, hostname: True
    try:
        #url = checkRedirect(url) #BEFORE CHECK IF THE URL IS REDIRECTED
        response = requests.head(url,timeout=180,allow_redirects=True, verify=False) #3 MINUTES
        if response.status_code < 400:   #IF FAILS WITH A HEAD REQUEST, WE TEST WITH A GET (HEAD MAY NOT BE SUPPORTED)
            return True
        else:
            response = requests.head(url,timeout=180,allow_redirects=True, verify=False)
            if response.status_code < 400:
                return True
            else:
                newUrl = response.url
                if newUrl != url:
                    response = requests.head(newUrl,timeout=180,allow_redirects=True, verify=False)
                    if response.status_code < 400:
                        return True
                    else:
                         response = requests.head(newUrl,timeout=180,allow_redirects=True, verify=False)
                         if response.status_code < 400:
                             return True
                         else:
                             return False
    except Exception as e:
        return False
    except requests.exceptions.SSLError as e:
        print(f"SSL Error: {e}")
        return False

def checkAvailabilityResourceHead(url):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/56.0.2924.76 Safari/537.36'}
    try:
        #url = checkRedirect(url) #BEFORE CHECK IF THE URL IS REDIRECTED
        response = requests.head(url,timeout=120) #3 MINUTES
        if response.status_code < 400:   #IF FAILS WITH A HEAD REQUEST, WE TEST WITH A GET (HEAD MAY NOT BE SUPPORTED)
            return True
        else:
            newUrl = response.url
            if newUrl != url:
                response = requests.head(newUrl,timeout=120)
                if response.status_code < 400:
                    return True
                else:
                    return False
    except:
        return False

def checkAvailabilityListResources(urlList):
    if len(urlList) > 0:
        for i in range(len(urlList)):
            available = checkAvailabilityResource(urlList[i])
            if available == True:
                return True
        return False
    return False

def getActiveDumps(urlList):
    url = []
    if len(urlList) > 0:
        for i in range(len(urlList)):
            available = checkAvailabilityResource(urlList[i])
            if available == True:
                url.append(urlList[i])
        return url
    return url

def getInactiveDumps(urlList):
    url = []
    if len(urlList) > 0:
        for i in range(len(urlList)):
            available = checkAvailabilityResource(urlList[i])
            if available == False:
                url.append(urlList[i])
        return url
    return url

def mergeResources(resourcesDH,resourcesLODC):
    if isinstance(resourcesDH,list) and len(resourcesDH) > 0: #MERGE THE TWO LISTS OF RESOURCES FROM DH E LODC AND DELETING DUPLICATE
        found = False
        for i in range(len(resourcesLODC)): 
            urlLODC = resourcesLODC[i].get('path')
            for j in range(len(resourcesDH)):    #COMPARE AN ITEM IN THE LIST OF RESOURCES FROM LOD CLOUD WITH EACH ITEM IN THE LIST OF RESOURCES FROM DATAHUB
                urlDH = resourcesDH[j].get('path')
                if urlLODC == urlDH:
                    found = True        #IF THE LINK TO THE RESOURCES IS THE SAME, THEN WE DON'T ADD THE ITEM TO THE LIST
            if found == False:
                resourcesDH.append(resourcesLODC[i])
            else:
                found = False
        return resourcesDH
    else:
        return resourcesLODC    #IF IN DATAHUB THERE AREN'T RESOURCES, PRINT ONLY THE RESOURCES IN LOD CLOUD

#INPUT LIST OF RESOURCES
#OUTPUT LIST OF RESOURCES WITH A FIELD STATUS. STATUS = ACTIVE IF URL IS ONLINE, STATUS = OFFLINE IF URL IS OFFLINE
def insertAvailability(resources):
    active = False
    for i in range(len(resources)):
        d = resources[i]
        url = d.get('path')
        active = checkAvailabilityResource(url)
        if active == True:
            d['status'] = 'active'
        else:
            d['status'] = 'offline'
    return resources

def checkhttps(url):
    if 'https' in url: 
         return True
    else:
        url = url.replace('http','https')
        return query.checkEndPoint(url)

def checkAvailabilityForDownload(resources):
    availability = 0
    if len(resources) == 0:
        availability = -1

        return availability
    else: 
        for i in range(len(resources)):
            d = resources[i]
            type = d.get('type')
            status = d.get('status')
            format = d.get('format')
            if isinstance(type,str):
                if type == 'full_download' and status == 'active':  
                    availability = 1
            if isinstance(format,str):
                if status == 'active':
                    availability = 1
                '''
                elif status == 'offline':
                    availability = 0
                if 'zip' in format and status == 'active':
                    availability = 1
                elif 'zip' in format and status == 'offline':
                    availability = 0
                if format == 'application/rdf+xml' and status == 'active':
                    availability = 1
                elif format == 'application/rdf+xml' and status == 'offline':
                    availability = 0
                if format == 'text/turtle' and status == 'active':
                    availability = 1
                elif format == 'text/turtle' and status == 'offline':
                    availability = 0
                if format == 'application/x-ntriples' and status == 'active':
                    availability = 1
                elif format == 'application/x-ntriples' and status == 'offline':
                    availability = 0
                if format == 'application/x-nquads' and status == 'active':
                    availability = 1
                elif format == 'application/x-nquads' and status == 'offline':
                    availability = 0
                if format == 'text/n3' and status == 'active':
                    availability = 1
                elif format == 'text/n3' and status == 'offline':
                    availability = 0
                if format == 'rdf' and status == 'active':
                    availability = 1
                elif format == 'rdf' and status == 'offline':
                    availability = 0
                if format == 'text/rdf+n3' and status == 'active':
                    availability = 1
                elif format == 'text/rdf+n3' and status == 'offline':
                    availability = 0
                if format == 'rdf/turtle' and status == 'active':
                    availability = 1
                elif format == 'rdf/turtle' and status == 'offline':
                    availability = 0
                '''
        return availability

def getLinkDownload(resources):
    urls = []
    availability = False
    for i in range(len(resources)):
        d = resources[i]
        type = d.get('type')
        status = d.get('status')
        format = d.get('format')
        if isinstance(type,str):
            if type == 'full_download' and status == 'active':  
                availability = True
                urls.append(d.get('path'))
        '''
        if isinstance(format,str):
            if status == 'active':
                availability = True
                urls.append(d.get('path'))
            if 'zip' in format and status == 'active':
                availability = True
                urls.append(d.get('path'))
            if format == 'application/rdf+xml' and status == 'active':
                availability = True
                urls.append(d.get('path'))
            if format == 'text/turtle' and status == 'active':
                availability = True
                urls.append(d.get('path'))
            if format == 'application/x-ntriples' and status == 'active':
                availability = True
                urls.append(d.get('path'))
            if format == 'application/x-nquads' and status == 'active':
                availability = True
                urls.append(d.get('path'))
            if format == 'text/n3' and status == 'active':
                availability = True
                urls.append(d.get('path'))
            if format == 'rdf' and status == 'active':
                availability = True
                urls.append(d.get('path'))
            if format == 'text/rdf+n3' and status == 'active':
                availability = True
                urls.append(d.get('path'))
            if format == 'rdf/turtle' and status == 'active':
                availability = True
                urls.append(d.get('path'))    
        ''' 
    return urls

def getLinkOfflineDump(resources):
    urls = []
    for i in range(len(resources)):
        d = resources[i]
        type = d.get('type')
        status = d.get('status')
        format = d.get('format')
        if isinstance(type,str):
            if type == 'full_download' and status == 'offline':  
                urls.append(d.get('path'))
        if isinstance(format,str):
            if 'ZIP' in format and status == 'offline':
                urls.append(d.get('path'))
            if 'zip' in format and status == 'offline':
                urls.append(d.get('path'))
            if format == 'application/rdf+xml' and status == 'offline':
                urls.append(d.get('path'))
            if format == 'text/turtle' and status == 'offline':
                urls.append(d.get('path'))
            if format == 'application/x-ntriples' and status == 'offline':
                urls.append(d.get('path'))
            if format == 'application/x-nquads' and status == 'offline':
                urls.append(d.get('path'))
            if format == 'text/n3' and status == 'offline':
                urls.append(d.get('path'))
            if format == 'rdf' and status == 'offline':
                urls.append(d.get('path'))
            if format == 'text/rdf+n3' and status == 'offline':
                urls.append(d.get('path'))
            if format == 'rdf/turtle' and status == 'offline':
                urls.append(d.get('path'))    
    return urls

def toObjectResources(resourcesDH):
    otResources = []
    for i in range(len(resourcesDH)):
        path = resourcesDH[i].get('path')
        format = resourcesDH[i].get('format')
        description = resourcesDH[i].get('description')
        status = resourcesDH[i].get('status')
        title = resourcesDH[i].get('title')
        type = resourcesDH[i].get('type',None)
        resource = Resources(path,title,description,status,format,type)
        otResources.append(resource)
    return otResources

def toObjectExternalLinks(externalLinks):
    exList = []
    if isinstance(externalLinks,dict):
        for i in externalLinks:
            key = i
            value = externalLinks.get(i)
            exLink = ExternalLink(key,value)
            exList.append(exLink)
        return exList
    else:
        return False
   
def calculatePageRank(nameKG,externalLinks):
    if isinstance(externalLinks,list):
        G = nx.Graph()
        for i in range(len(externalLinks)):
            link = externalLinks[i]
            value = str(link.value)
            value = re.sub("[^\d\.]", "",value)
            G.add_edge(nameKG,link.nameKG,weight=value)
        pr = nx.pagerank(G)
        return pr.get(nameKG)
        #pos = nx.spring_layout(G, k=0.8)
        #nx.draw(G,pos,with_labels=True,width=0.4,node_size=400)
        #pos = nx.spring_layout(G)
        #nx.draw_networkx_edge_labels(G,pos)
        #plt.show()
    else:
        return 0

def getDegreeOfConnection(nameKG,externalLinks):
    if isinstance(externalLinks,list):
        G = nx.Graph()
        for i in range(len(externalLinks)):
            link = externalLinks[i]
            value = str(link.value)
            value = re.sub("[^\d\.]", "",value)
            G.add_edge(nameKG,link.nameKG,weight=value)
        degree = G.degree(nbunch=nameKG)   #ONLY THE DEGREE OF THE GRAPH WE ARE ANALYZING
        return degree

def getCentrality(nameKG,externalLinks):
    if isinstance(externalLinks,list):
        G = nx.Graph()
        for i in range(len(externalLinks)):
            link = externalLinks[i]
            value = str(link.value)
            value = re.sub("[^\d\.]", "",value)
            G.add_edge(nameKG,link.nameKG,weight=value)
        degreeCentrality = nx.degree_centrality(G)
        return degreeCentrality.get(nameKG)

def getClusteringCoefficient(nameKG,externalLinks):
    if isinstance(externalLinks,list):
        G = nx.Graph()
        for i in range(len(externalLinks)):
            link = externalLinks[i]
            value = str(link.value)
            value = re.sub("[^\d\.]", "",value)
            G.add_edge(nameKG,link.nameKG,weight=value)
        clusteringCoefficient = nx.clustering(G,nameKG)
        return clusteringCoefficient

def getThroughput(accessUrl):
    count = 0
    countList = []
    for i in range(10):
        count = 0
        start_time = time.time()
        while (time.time() - start_time) < 1:
            query.TPQuery(accessUrl,count)
            count = count +1
        countList.append(count)
    return countList

def getThroughputNoOff(accessUrl):
    count = 0
    countList = []
    for i in range(5):
        count = 0
        start_time = time.time()
        while (time.time() - start_time) < 1:
            query.checkEndPoint(accessUrl)
            count = count +1
        countList.append(count)
    return countList

def getUrlVoID(otResources):
    if isinstance(otResources,list):
        for i in range(len(otResources)):
            resource = otResources[i]
            if resource.format is not None:
                if resource.format == 'meta/void' and resource.status == 'active':
                    urlV = resource.url
                    if isinstance(urlV,str):
                        return urlV
                elif resource.title is not None:
                    if 'void' in resource.title and resource.status == 'active':
                        urlV = resource.url
                        if isinstance(urlV,str):
                            return urlV
    else:
        return False


def getNumberResultsLOV(jsonFile):
    if isinstance(jsonFile,dict):
        totalResults = jsonFile.get('total_results')
        totalResults = int(totalResults)
        if totalResults > 0:
            return True
        else:
            return False
    else:
        return False

def checkURI(uri):
    try:
        r = requests.head(uri,timeout=1)
        if r.status_code == 200:
            return True
        else:
            return False
    except: 
        return False

def validateURI(uri):
    try:
        uri = uri.strip()
        result = urlparse(uri)
        return bool(result.scheme) and bool(result.netloc)
    except ValueError:
        return False

def xmlToDict(results):
    dictList = []
    literalList = results.getElementsByTagName("result")
    for node in literalList:
        alist = node.getElementsByTagName('binding')
        d = {}
        for node2 in alist:
            if node2.getAttribute('name') == 's':
                uriList = node2.getElementsByTagName('uri')
                literalList = node2.getElementsByTagName('literal')
                uriList = uriList+literalList
                for a in uriList:
                    ds = {}
                    uri = a.firstChild.data
                    ds['value'] = uri
                d['s'] = ds
            elif node2.getAttribute('name') == 'o':
                uriList2 = node2.getElementsByTagName('uri')
                literalList2 = node2.getElementsByTagName('literal')
                uriList2 = uriList2 + literalList2
                for a in uriList2:
                    do = {}
                    obj = a.firstChild.data
                    do['value'] = obj
                d['o'] = do
        dictList.append(d)
    return dictList

def xmlToDictSP(results):
    dictList = []
    literalList = results.getElementsByTagName("result")
    for node in literalList:
        alist = node.getElementsByTagName('binding')
        d = {}
        for node2 in alist:
            if node2.getAttribute('name') == 's':
                uriList = node2.getElementsByTagName('uri')
                literalList = node2.getElementsByTagName('literal')
                uriList = uriList+literalList
                for a in uriList:
                    ds = {}
                    uri = a.firstChild.data
                    ds['value'] = uri
                d['s'] = ds
            elif node2.getAttribute('name') == 'p':
                uriList2 = node2.getElementsByTagName('uri')
                literalList2 = node2.getElementsByTagName('literal')
                uriList2 = uriList2 + literalList2
                for a in uriList2:
                    do = {}
                    obj = a.firstChild.data
                    do['value'] = obj
                d['p'] = do
        dictList.append(d)
    return dictList


def xmlToDictO(results):
    dictList = []
    literalList = results.getElementsByTagName("result")
    for node in literalList:
        alist = node.getElementsByTagName('binding')
        d = {}
        for node2 in alist:
            if node2.getAttribute('name') == 'o':
                uriList = node2.getElementsByTagName('uri')
                literalList = node2.getElementsByTagName('literal')
                uriList = uriList+literalList
                for a in uriList:
                    ds = {}
                    if a.firstChild is not None:
                        uri = a.firstChild.data
                        ds['value'] = uri
                d['o'] = ds
        dictList.append(d)
    return dictList

def xmlToDictS(results):
    dictList = []
    literalList = results.getElementsByTagName("result")
    for node in literalList:
        alist = node.getElementsByTagName('binding')
        d = {}
        for node2 in alist:
            if node2.getAttribute('name') == 's':
                uriList = node2.getElementsByTagName('uri')
                literalList = node2.getElementsByTagName('literal')
                uriList = uriList+literalList
                for a in uriList:
                    ds = {}
                    if a.firstChild is not None:
                        uri = a.firstChild.data
                        ds['value'] = uri
                d['s'] = ds
        dictList.append(d)
    return dictList

def xmlToDictP(results):
    dictList = []
    literalList = results.getElementsByTagName("result")
    for node in literalList:
        alist = node.getElementsByTagName('binding')
        d = {}
        for node2 in alist:
            if node2.getAttribute('name') == 'p':
                uriList = node2.getElementsByTagName('uri')
                literalList = node2.getElementsByTagName('literal')
                uriList = uriList+literalList
                for a in uriList:
                    ds = {}
                    if a.firstChild is not None:
                        uri = a.firstChild.data
                        ds['value'] = uri
                d['p'] = ds
        dictList.append(d)
    return dictList

def xmlToDictSPO(results):
    """Convert XML bindings to the same term dictionaries as SPARQL JSON."""
    rows = []
    for result in results.getElementsByTagName('result'):
        row = {}
        for binding in result.getElementsByTagName('binding'):
            for term in binding.childNodes:
                if term.nodeType != term.ELEMENT_NODE:
                    continue
                value = ''.join(node.data for node in term.childNodes
                                if node.nodeType in (node.TEXT_NODE, node.CDATA_SECTION_NODE))
                parsed = {'type': term.localName, 'value': value}
                for attribute in ('datatype', 'xml:lang'):
                    if term.hasAttribute(attribute):
                        parsed[attribute] = term.getAttribute(attribute)
                row[binding.getAttribute('name')] = parsed
                break
        rows.append(row)
    return rows


def searchString(stringList,toFind):
    for i in range(len(stringList)):
        if toFind in stringList[i]:
            return True
    return False

def getRegex(dataType):
    d = {
        'http://www.w3.org/2001/XMLSchema#integer' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#double' : '(\+|-)?([0-9]+(\.[0-9]*)?|\.[0-9]+)([Ee](\+|-)?[0-9]+)? |(\+|-)?INF|NaN',
        'http://www.w3.org/2001/XMLSchema#float' : '(\+|-)?([0-9]+(\.[0-9]*)?|\.[0-9]+)([Ee](\+|-)?[0-9]+)?|(\+|-)?INF|NaN',
        'http://www.w3.org/2001/XMLSchema#any' : '.*',
        'http://www.w3.org/2001/XMLSchema#decimal' : '(\+|-)?([0-9]+(\.[0-9]*)?|\.[0-9]+)',
        'http://www.w3.org/2001/XMLSchema#time' : '(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\.[0-9]+)?|(24:00:00(\.0+)?))(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'http://www.w3.org/2001/XMLSchema#date' : '-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'http://www.w3.org/2001/XMLSchema#dateTime' : '-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\.[0-9]+)?|(24:00:00(\.0+)?))(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'http://www.w3.org/2001/XMLSchema#dateTimeStamp': '-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\.[0-9]+)?|(24:00:00(\.0+)?))(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?.*(Z|(\+|-)[0-9][0-9]:[0-9][0-9])',
        'http://www.w3.org/2001/XMLSchema#string' : '.*',
        'http://www.w3.org/2001/XMLSchema#gYear' : '-?([1-9][0-9]{3,}|0[0-9]{3})(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'http://www.w3.org/2001/XMLSchema#gMonth' : '--(0[1-9]|1[0-2])(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'http://www.w3.org/2001/XMLSchema#gDay' : '---(0[1-9]|[12][0-9]|3[01])(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'http://www.w3.org/2001/XMLSchema#gYearMonth' : '-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'http://www.w3.org/2001/XMLSchema#gMonthDay' : '--(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'http://www.w3.org/2001/XMLSchema#duration' : '''-?P( ( ( [0-9]+Y([0-9]+M)?([0-9]+D)?
       | ([0-9]+M)([0-9]+D)?
       | ([0-9]+D)
       )
       (T ( ([0-9]+H)([0-9]+M)?([0-9]+(\.[0-9]+)?S)?
          | ([0-9]+M)([0-9]+(\.[0-9]+)?S)?
          | ([0-9]+(\.[0-9]+)?S)
          )
       )?
    )
  | (T ( ([0-9]+H)([0-9]+M)?([0-9]+(\.[0-9]+)?S)?
       | ([0-9]+M)([0-9]+(\.[0-9]+)?S)?
       | ([0-9]+(\.[0-9]+)?S)
       )
    )
  )''',
        'http://www.w3.org/2001/XMLSchema#yearMonthDuration' : '[^DT]*',
        'http://www.w3.org/2001/XMLSchema#dayTimeDuration' : '[^YM]*[DT].*',
        'http://www.w3.org/2001/XMLSchema#byte' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#short' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#long' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#unsignedByte' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#unsignedShort' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#unsignedInt' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#unsignedLong' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#positiveInteger' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#nonNegativeInteger' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#negativeInteger' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#nonPositiveInteger' : '[\-+]?[0-9]+',
        'http://www.w3.org/2001/XMLSchema#hexBinary' : '([0-9a-fA-F]{2})*',
        'http://www.w3.org/2001/XMLSchema#base64Binary' : '((([A-Za-z0-9+/] ?){4})*(([A-Za-z0-9+/] ?){3}[A-Za-z0-9+/]|([A-Za-z0-9+/] ?){2}[AEIMQUYcgkosw048] ?=|[A-Za-z0-9+/] ?[AQgw] ?= ?=))?',
        'http://www.w3.org/2001/XMLSchema#language' : '[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})*',
        'http://www.w3.org/2001/XMLSchema#normalizedString' : '^\S+$',
        'http://www.w3.org/2001/XMLSchema#NMTOKEN' : '\c+',
        'http://www.w3.org/2001/XMLSchema#Name' : '\i\c*',
        'http://www.w3.org/2001/XMLSchema#NCName' : '\i\c* ∩ [\i-[:]][\c-[:]]*',
        'http://www.w3.org/2001/XMLSchema#boolean' : '^(?i:true|false|0|1)$',
         #ALTERNATIVE METHOD TO INDICATE DATATYPE
        'xsd:integer' : '[\-+]?[0-9]+',
        'xsd:double' : '(\+|-)?([0-9]+(\.[0-9]*)?|\.[0-9]+)([Ee](\+|-)?[0-9]+)? |(\+|-)?INF|NaN',
        'xsd:float' : '(\+|-)?([0-9]+(\.[0-9]*)?|\.[0-9]+)([Ee](\+|-)?[0-9]+)?|(\+|-)?INF|NaN',
        'xsd:any' : '.*',
        'xsd:decimal' : '(\+|-)?([0-9]+(\.[0-9]*)?|\.[0-9]+)',
        'xsd:time' : '(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\.[0-9]+)?|(24:00:00(\.0+)?))(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'xsd:date' : '-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'xsd:dateTime' : '-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\.[0-9]+)?|(24:00:00(\.0+)?))(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'xsd:dateTimeStamp': '-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T(([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\.[0-9]+)?|(24:00:00(\.0+)?))(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?.*(Z|(\+|-)[0-9][0-9]:[0-9][0-9])',
        'xsd:string' : '.*',
        'xsd:gYear' : '-?([1-9][0-9]{3,}|0[0-9]{3})(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'xsd:gMonth' : '--(0[1-9]|1[0-2])(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'xsd:gDay' : '---(0[1-9]|[12][0-9]|3[01])(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'xsd:gYearMonth' : '-?([1-9][0-9]{3,}|0[0-9]{3})-(0[1-9]|1[0-2])(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'xsd:gMonthDay' : '--(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])(Z|(\+|-)((0[0-9]|1[0-3]):[0-5][0-9]|14:00))?',
        'xsd:duration' : '''-?P( ( ( [0-9]+Y([0-9]+M)?([0-9]+D)?
       | ([0-9]+M)([0-9]+D)?
       | ([0-9]+D)
       )
       (T ( ([0-9]+H)([0-9]+M)?([0-9]+(\.[0-9]+)?S)?
          | ([0-9]+M)([0-9]+(\.[0-9]+)?S)?
          | ([0-9]+(\.[0-9]+)?S)
          )
       )?
    )
  | (T ( ([0-9]+H)([0-9]+M)?([0-9]+(\.[0-9]+)?S)?
       | ([0-9]+M)([0-9]+(\.[0-9]+)?S)?
       | ([0-9]+(\.[0-9]+)?S)
       )
    )
  )''',
        'xsd:yearMonthDuration' : '[^DT]*',
        'xsd:dayTimeDuration' : '[^YM]*[DT].*',
        'xsd:byte' : '[\-+]?[0-9]+',
        'xsd:short' : '[\-+]?[0-9]+',
        'xsd:long' : '[\-+]?[0-9]+',
        'xsd:unsignedByte' : '[\-+]?[0-9]+',
        'xsd:unsignedShort' : '[\-+]?[0-9]+',
        'xsd:unsignedInt' : '[\-+]?[0-9]+',
        'xsd:unsignedLong' : '[\-+]?[0-9]+',
        'xsd:positiveInteger' : '[\-+]?[0-9]+',
        'xsd:nonNegativeInteger' : '[\-+]?[0-9]+',
        'xsd:negativeInteger' : '[\-+]?[0-9]+',
        'xsd:nonPositiveInteger' : '[\-+]?[0-9]+',
        'xsd:hexBinary' : '([0-9a-fA-F]{2})*',
        'xsd:base64Binary' : '((([A-Za-z0-9+/] ?){4})*(([A-Za-z0-9+/] ?){3}[A-Za-z0-9+/]|([A-Za-z0-9+/] ?){2}[AEIMQUYcgkosw048] ?=|[A-Za-z0-9+/] ?[AQgw] ?= ?=))?',
        'xsd:language' : '[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})*',
        'xsd:normalizedString' : '^\S+$',
        'xsd:NMTOKEN' : '\c+',
        'xsd:Name' : '\i\c*',
        'xsd:NCName' : '\i\c* ∩ [\i-[:]][\c-[:]]*',
        'xsd:boolean' : '^(?i:true|false|0|1)$'



    }

    regex = d.get(dataType,None)
    return regex

def checkString(regex,string):
    match = re.fullmatch(regex,string)
    if match is not None:
        return True
    else:
        return False

def trasforrmToRegex(pattern):
    pattern = '^' + pattern
    pattern = pattern.replace('.',r'\\.')
    pattern = pattern.replace('(',r'\\(')
    pattern = pattern.replace(')',r'\\)')
    pattern = pattern.replace('[',r'\\[')
    pattern = pattern.replace(']',r'\\]')
    pattern = pattern.replace('+',r'\\+')
    pattern = pattern.replace('*',r'\\*')
    pattern = pattern.replace('?',r'\\?')
    pattern = pattern.replace('$',r'\\$')
    return pattern

def skipCheckSSL():
    try:
        _create_unverified_https_context = ssl._create_unverified_context
    except AttributeError:
        # Legacy Python that doesn't verify HTTPS certificates by default
        pass
    else:
    # Handle target environment that doesn't support HTTPS verification
        ssl._create_default_https_context = _create_unverified_https_context

def binarySearch(arr,l,r,x):
    while l<= r:
        mid = l + (r - l) // 2

        if arr[mid] == x:
            return mid
        elif arr[mid] < x:
            l = mid + 1
        else:
            r = mid - 1 
    return -1  #IF WE REACH HERE, THEN THE ELEMENT WAS NOT PRESENT

def getURINamespace(uris):
    namespaces = []
    for uri in uris:
        r = checkURI(uri)
        if  r == True:
            if '#' in uri:
                splittedUri = uri.split('#',1)
                namespace = splittedUri[0]
                namespaces.append(namespace)
    namespaces = list(dict.fromkeys(namespaces))
    return namespaces

def getNormalizedScore(min,max,score):
    if max > min:
        return (score - min) / (max - min) * 100
    else:
        return score

def removeProblematicEndpoint(kgs):
    to_remove = ['b3kat','lotico','UniProt','uniprot','uniprot-citations','uniprot-databases',
                 'uniprot-metadata','uniprot-taxonomy','uniprot-uniparc','uniprot-unipathway','uniprotkb','uniref'
                 'data-open-ac-uk','isocat','allie-abbreviation-and-long-form-database-in-life-science']
    for kg_to_remove in to_remove:
        if kg_to_remove in kgs:
            kgs.remove(kg_to_remove)


def enableForDownload(filename):
    here = os.path.dirname(os.path.abspath(__file__))
    save_path = os.path.join(here,'./Analysis results')
    save_path = os.path.join(save_path, filename+".csv")
    #filename = os.path.basename(filename)
    #save_path = save_path + filename
    dirDown = os.path.join(here,'/var/www/html')
    dirDown = os.path.join(dirDown,filename+".csv")
    shutil.copyfile(save_path,dirDown)
    
def enableNewData():
    here = os.path.dirname(os.path.abspath(__file__))
    csvJS = os.path.join(here,'./Graphs Visualization JS/CSVforJS')
    p = Path(csvJS)
    files = list(p.glob('*.csv'))
    for file in files:
        filename = str(file.stem)
        save_path = os.path.join(here,'./Graphs Visualization JS/CSVforJS')
        save_path = os.path.join(save_path, filename+".csv")    
        #filename = os.path.basename(filename)
        #save_path = save_path + filename
        dirDown = os.path.join(here,'/var/www/html/CSVforJS')
        dirDown = os.path.join(dirDown,filename+".csv")
        shutil.copyfile(save_path,dirDown)
    here = os.path.dirname(os.path.abspath(__file__))
    save_path = os.path.join(here,'./Graphs Visualization JS')
    save_path = os.path.join(save_path, 'KGid.txt')
    dirDown = os.path.join(here,'/var/www/html')
    dirDown = os.path.join(dirDown,'KGid.txt')
    shutil.copyfile(save_path,dirDown)
    
def to_list(old_values):
    if isinstance(old_values,str):
        old_values = old_values.split(';')
    
    return old_values

def normalize_score(score):
    return (score) * 100

def write_time(kg,time,metric,dimension,analysis_date):
    here = os.path.dirname(os.path.abspath(__file__))
    from result_paths import results_dir
    save_path = str(results_dir())
    save_path = os.path.join(save_path, f"performance-{analysis_date}.txt")
    with _WRITE_TIME_LOCK:
        with open(save_path,'a') as file:
                file.write(f'{dimension} | {metric} for {kg} took {time}s\n')

def update_local_kgs_spnapshot():
    url = "http://www.isislab.it:12280/kgsearchengine/brutalsearch?"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
    
    here = os.path.dirname(os.path.abspath(__file__))
    save_path = os.path.join(here,'./API')
    save_path = os.path.join(save_path,"kgs_metadata_snapshot.json")
    with open(save_path, 'w') as json_file:
        json.dump(data, json_file, indent=4)

def load_kgs_metadata_from_snap():
    here = os.path.dirname(os.path.abspath(__file__))
    save_path = os.path.join(here,'./API')
    save_path = os.path.join(save_path,"kgs_metadata_snapshot.json")
    with open(save_path, 'r') as json_file:
        kgs_metadata = json.load(json_file)
        results = kgs_metadata.get('results')
        kgfound = []
        for i in range(len(results)):
            d = results[i]
            id = d.get('id')
            name = d.get('title')
            kgfound.append((id,name))
        return kgfound

def if_list_return_int(metric):
    if(isinstance(metric,list)):
        return len(metric)
    else:
        return metric

def extract_media_type(resources_metadata):
    media_type = []
    for resource in resources_metadata:
        if 'format' in resource:
            if isinstance(resource['format'],str):
                if 'example' not in resource['format']:
                    media_type.append(resource['format'])
    
    return media_type


def check_common_acceppted_format(media_types):
    common_acceppted_format = ['application/rdf+xml','application/rdf+xml','text/turtle','application/x-ntriples','application/x-nquads', 'application/n-triples',
                               'application/trig','text/n3','rdf','text/rdf+n3','rdf/turtle','plain/text','application/octet-stream','application/x-gzip','gzip:ntriples']
    if isinstance(media_types,list):
        for media_type in media_types:
            if isinstance(media_type,str):
                if media_type.lower() in common_acceppted_format:
                    return True

        return False 
    else:
        return False

def check_if_zipped_dump(media_types):
    zipped_formats = ['application/x-gzip','application/gzip','application/zip','application/x-zip-compressed','multipart/x-zip']
    if isinstance(media_types,list):
        for media_type in media_types:
            if isinstance(media_type,str):
                if media_type.lower() in zipped_formats:
                    return True

        return False
    else:
        return False

def url_points_to_graph_file(url):
    SUPPORTED_EXTENSIONS = ['.ttl', '.rdf', '.nt', '.jsonld', '.xml']
    # Reject malformed catalogue links before urllib3 attempts hostname parsing.
    if not is_url(url):
        return False
    try:
        response = requests.head(url, allow_redirects=True, timeout=10)
        if response.status_code != 200:
            return False

        # Check content-type header
        content_type = response.headers.get('Content-Type', '')
        if any(ct in content_type for ct in ['text/turtle', 'application/ld+json', 'application/rdf+xml', 'application/n-triples']):
            return True

        # Check file extension
        if any(url.lower().endswith(ext) for ext in SUPPORTED_EXTENSIONS):
            return True

        return False

    except requests.RequestException:
        return False


def is_valid_void_url(url):
    try:
        response = requests.head(url, timeout=30, allow_redirects=True)
        if 'text/html' in response.headers.get('Content-Type', ''):
            return False
        return True
    except Exception as e:
        return False

def clean_dqv_values(input_file, output_file, target_metric="<http://example.org/metric/Description>"):
    here = os.path.dirname(os.path.abspath(__file__))
    input_file = os.path.join(here,input_file)
    output_file = os.path.join(here,output_file)

    def clean_value(value):
        value = re.sub(r'\s+', ' ', value).strip()  # Normalize spaces
        value = value.replace("'", " ").replace('"', '')
        return value
    
    with open(input_file, "r", encoding="utf-8") as infile, open(output_file, "w", encoding="utf-8") as outfile:
        inside_target_block, multiline = False, False
        new_value_buffer = None
        
        for line in infile:
            stripped = line.strip()
            
            if stripped.startswith("dqv:isMeasurementOf") and target_metric in stripped:
                inside_target_block = True
            
            if inside_target_block and stripped.startswith("dqv:value"):
                multiline = not stripped.endswith('^^xsd:string ;')
                new_value_buffer = stripped.split('dqv:value', 1)[1].strip().strip('"')
                continue
            
            if multiline:
                if stripped.endswith('^^xsd:string ;'):
                    new_value_buffer += ' ' + stripped.strip().strip('"')
                    multiline = False
                else:
                    new_value_buffer += ' ' + stripped.strip().strip('"')
                continue
            
            if new_value_buffer is not None:
                cleaned_value = clean_value(new_value_buffer)
                outfile.write(f'    dqv:value "{cleaned_value}"^^xsd:string ;\n')
                new_value_buffer, inside_target_block = None, False
                continue
            
            outfile.write(line)

def is_valid_void_url(url):
    try:
        response = requests.head(url, timeout=30, allow_redirects=True)
        if 'text/html' in response.headers.get('Content-Type', ''):
            return False
        return True
    except Exception as e:
        return False
    
def return_updated_sparql_endpoint(id_kg):
    if id_kg == 'hungarian-national-library-catalog':
        return 'http://setaria.oszk.hu/sparql'
    if id_kg == 'deutsche-biographie':
        return 'https://data.deutsche-biographie.de/about/#sparql'
    if id_kg == 'culturalinkeddata':
        return 'https://datos.bne.es/sparql'
    if id_kg == 'dutch-ships-and-sailors':
        return 'https://dutchshipsandsailors.nl/?page_id=50'
    if id_kg == 'geographic-names-information-system-gnis':
        return 'https://gnis-ld.org/queries'
    if id_kg == 'the-european-library-open-dataset':
        return 'https://sparql.europeana.eu/'
    if id_kg == 'zbw-pressemappe20':
        return 'https://zbw.eu/beta/sparql/pm20/query'
    
    return False

def return_updated_rdf_dump(id_kg):
    dumps = [{
        'path' : '',
        'type' : 'full_download',
        'status' : '',
        'format' : ''
    }]
    if id_kg == 'pali-english-lexicon':
        dumps[0]['path'] = 'https://dictionary.sutta.org/'
        return dumps
    if id_kg == 'data-incubator-discogs':
        dumps[0]['path'] = 'http://archive.org/download/kasabi/discogs.gz'
        return dumps
    if id_kg == 'dbtropes':
        dumps[0]['path'] = 'http://dbtropes.org/static/dbtropes.zip'
        return dumps
    if id_kg == 'data-incubator-moseley':
        dumps[0]['path'] = 'https://archive.org/download/kasabi/moseley-folk-festival-data.gz'
        return dumps
    if id_kg == 'enslaved.org':
        dumps[0]['path'] = 'https://docs.enslaved.org/lod/'
        return dumps
    if id_kg == 'gutenberg':
        dumps[0]['path'] = 'https://github.com/alexdma/gutenberg-ld?tab=readme-ov-file'
        return dumps
    if id_kg == 'dutch-ships-and-sailors':
        dumps[0]['path'] = 'https://github.com/biktorrr/dss'
        return dumps
    if id_kg == 'dm2e':
        dumps[0]['path'] = 'https://github.com/dm2e'
        return dumps
    if id_kg == 'jita':
        dumps[0]['path'] = 'https://github.com/gbv/JITA?tab=readme-ov-file'
        return dumps
    if id_kg == 'eventkg':
        dumps[0]['path'] = 'https://github.com/saraabdollahi/EventKG-Click'
        dumps.append({
            'path' : 'https://zenodo.org/records/3568387',
            'type' : 'full_download',
            'status' : '',
            'format' : ''
        })
        return dumps
    if id_kg == 'roceeh-road':
        dumps[0]['path'] = 'https://github.com/gbv/JITA?tab=readme-ov-file'
        return dumps
    if id_kg == 'lcsh':
        dumps[0]['path'] = 'https://id.loc.gov/download/'
        return dumps
    if id_kg == 'lcsubjects':
        dumps[0]['path'] = 'https://id.loc.gov/download/'
        return dumps
    if id_kg == 'talis-openlibrary':
        dumps[0]['path'] = 'https://openlibrary.org/developers/dumps'
        return dumps
    if id_kg == 'bncf-ns':
        dumps[0]['path'] = 'https://www.data.gov.uk/dataset/6fa6a421-e515-4ab7-bbd6-1e60c2b60706/the-linked-open-british-national-bibliography'
        return dumps
    if id_kg == 'http:cultural-opposition.eu':
        dumps[0]['path'] = 'https://zenodo.org/records/3333540'
        return dumps

    return False
    
def check_publisher_info(kg_quality):
    author_query = 1 if kg_quality.verifiability.authorQ != '-' and kg_quality.verifiability.authorQ != False and len(kg_quality.verifiability.authorQ) > 0 else 0

    author_metadata = 0
    if kg_quality.verifiability.authorM not in [False,'False']:
        if not re.fullmatch(r"Name:\s*absent,\s*email:\s*absent", kg_quality.verifiability.authorM, re.IGNORECASE):
            author_metadata = 1

    contributors = 1 if kg_quality.verifiability.contributor != '-' and kg_quality.verifiability.contributor != False and len(kg_quality.verifiability.contributor) > 0 else 0

    publishers = 1 if kg_quality.verifiability.publisher != '-' and kg_quality.verifiability.publisher != False and len(kg_quality.verifiability.publisher) > 0 else 0


    sources = 0
    if kg_quality.verifiability.sources.name not in ['absent','Absent','', False] or kg_quality.verifiability.sources.web not in ['absent','Absent','', False] or kg_quality.verifiability.sources.email not in ['absent','Absent','', False]:
        sources = 1

    return 1 if author_query or author_metadata or contributors or publishers or sources else 0

def find_search_engine_from_keywords(kg_id):
    keywords = Aggregator.getKeywords(kg_id)
    for keyword in keywords:
        keyword = keyword.strip()
        if any(k in keyword for k in ['github', 'zenodo', 'fairsharing']):
            return 1
    return 0
    
def check_if_fair_vocabs(vocabs):
    total_vocabs = len(vocabs)
    fair_vocabularies_defined = []
    for vocab in vocabs:
        vocab = vocab.strip()
        if vocab in fair_vocabularies:
            fair_vocabularies_defined.append(vocab)
    return len(fair_vocabularies_defined) / total_vocabs if total_vocabs > 0 else 0

def check_at_least_sparql_on(sparql_url):
    '''
    Check if the SPARQL endpoint return a 200 status, also if the sparql editor is not interoperable
    '''
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(sparql_url, headers=headers, timeout=10)
        
        if 200 <= response.status_code < 300:
            return 1
        else:
            return 0
        
    except requests.exceptions.RequestException as e:
        # Handle any exceptions that may occur
        return 0

def save_only_unique_values(string_list):
    counts = Counter(string_list)

    unique_strings = [s for s in string_list if counts[s] == 1]
    
    return unique_strings

def save_only_regex(string_list):
    valid_regexes = []
    for s in string_list:
        try:
            re.compile(s)
            valid_regexes.append(s)
        except re.error:
            pass  # Skip if it's not a valid regex

    return valid_regexes

def is_url(string):
    if not isinstance(string, str) or not string.strip():
            return False
        
    try:
        parsed = urlparse(string)
    except Exception:
        return False
    
    netloc = parsed.netloc
    
    # Quick checks first (fail fast)
    if (not netloc or 
        parsed.scheme not in ("http", "https") or
        " " in netloc or
        ".." in netloc or 
        netloc[0] == "." or 
        netloc[-1] == "."):
        return False
    
    # Check for control characters (ASCII < 33)
    if any(ord(c) < 33 for c in netloc):
        return False
    
    # Validate netloc format with pre-compiled regex
    if not _NETLOC_PATTERN.match(netloc):
        return False
    
    # Extract domain (remove port if present)
    domain = netloc.split(':', 1)[0] if ':' in netloc else netloc
    
    # Validate domain labels
    labels = domain.split('.')
    for label in labels:
        label_len = len(label)
        # Combined check for efficiency
        if not label_len or label_len > 63 or not (label[0].isalnum() and label[-1].isalnum()):
            return False
    
    return True


def is_subtitle(text):
    # Check for common subtitle patterns (e.g., "00:00:00,000 --> 00:00:05,000")
    if re.search(r'\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}', text):
        return True
    
    sentences = sent_tokenize(text)
    if len(sentences) == 0:
        return False
    avg_len = sum(len(word_tokenize(s)) for s in sentences) / len(sentences)
    
    if avg_len < 8:
        return True
    
    return False

def check_metadata_media_type(sparql_endpoint, void_file_url, resources, media_type):
    checked_objects = []
    checked_object_urls = set()
    matching_objects = []
    errors = []

    def check_objects(objects):
        for obj in objects:
            path = getattr(obj, "url", obj)
            if not isinstance(path, str) or not path or not is_url(path) or path in checked_object_urls:
                continue

            checked_object_urls.add(path)
            checked_objects.append(path)
            try:
                response = requests.head(path, timeout=10, allow_redirects=True)
                status = response.status_code
                if isinstance(status, int) and not 200 <= status < 300:
                    errors.append(f"{path} returned HTTP {status}")
                    continue
                content_type = str(response.headers.get("Content-Type") or "").lower().strip()
                if content_type.startswith(media_type):
                    matching_objects.append(path)
            except Exception as error:
                errors.append(f"{path} raised {type(error).__name__}")

    # Check Search Engine Metadata resources
    if isinstance(resources, list) and len(resources) > 0:
        check_objects(resources)

    # Check VoID file
    if is_url(void_file_url):
        try:
            void_file = VoIDAnalyses.parseVoID(void_file_url)
            if void_file is False:
                errors.append(f"Unable to read VoID metadata from {void_file_url}")
            else:
                objects = VoIDAnalyses.get_all_obj(void_file)
                if isinstance(objects, (list, tuple)):
                    check_objects(objects)
        except Exception as error:
            errors.append(f"VoID metadata raised {type(error).__name__}")

    # Check SPARQL endpoint
    if is_url(sparql_endpoint):
        try:
            objects = query.get_all_obj_in_meta(sparql_endpoint)

            if isinstance(objects, list):
                check_objects(objects)
            else:
                errors.append("SPARQL metadata query did not return a usable result")
        except Exception as error:
            errors.append(f"SPARQL metadata query raised {type(error).__name__}")

    media_label = media_type.rstrip("/")
    if matching_objects:
        details = f"Found {len(matching_objects)} {media_label} resources in metadata: {matching_objects}"
    else:
        details = f"No {media_label} resources found in metadata (0 found). Checked {len(checked_objects)} objects: {checked_objects[:5]}"
    if errors:
        details += f". Encountered {len(errors)} probe errors. " + "; ".join(errors[:5])
    return int(bool(matching_objects)), details


def evaluate_metadata_media_type(sparql_endpoint, void_file_url, resources, media_type):
    label = media_type.rstrip('/')
    try:
        result = run_with_timeout(
            check_metadata_media_type, args=(sparql_endpoint, void_file_url, resources, media_type), timeout=3600
        )
    except Exception as error:
        return 0, f"The {label} metadata calculation raised {type(error).__name__}: {error}"
    return result if result else (0, f"The {label} metadata calculation did not complete")


def media_presence_audit(sparql_endpoint, media_type, details, count=0):
    """Add presence evidence to a zero coverage result without changing the score."""
    if count > 0:
        return (f"{details}. Retrieved links confirm that {media_type} is present. "
                "Coverage requires a valid total resource count.")

    present = query.has_media_resources(sparql_endpoint, media_type)
    if present is True:
        return (f"{details}. A separate SPARQL check found at least one {media_type} statement. "
                "This confirms presence. The coverage score remains 0.")
    if present is False:
        return f"{details}. The presence check found no matching {media_type} statements."
    return f"{details}. The {media_type} presence check was inconclusive."


def check_sign_lang_string(string):
    sign_pattern = re.compile(r"signlanguage|sgn|ase|bfi|fsl|libras|lsf", re.IGNORECASE)
    return bool(sign_pattern.search(string))


def _response_size_bytes(headers):
    content_range = headers.get('Content-Range', '')
    if '/' in content_range:
        size = content_range.rsplit('/', 1)[-1]
    else:
        size = headers.get('Content-Length')
    if not size or size == '*':
        return None
    try:
        return int(size)
    except (TypeError, ValueError):
        return None


def estimate_file_size_gb(url, sample_bytes=5_000_000):
    """Return a remote file's exact size when exposed by HTTP headers."""
    try:
        response = requests.head(url, allow_redirects=True, timeout=10)
        if 200 <= response.status_code < 400:
            size = _response_size_bytes(response.headers)
            if size is not None:
                return size / (1024 ** 3)
    except requests.RequestException:
        pass

    range_size = max(1, int(sample_bytes))
    try:
        with requests.get(
            url,
            headers={'Range': f'bytes=0-{range_size - 1}'},
            allow_redirects=True,
            stream=True,
            timeout=10,
        ) as response:
            if 200 <= response.status_code < 400:
                size = _response_size_bytes(response.headers)
                if size is not None:
                    return size / (1024 ** 3)
    except requests.RequestException:
        return None
    return None

def count_syllables(word):
    word = word.lower()
    vowels = "aeiouy"
    syllables = 0
    prev_char_was_vowel = False
    
    for char in word:
        if char in vowels:
            if not prev_char_was_vowel:
                syllables += 1
                prev_char_was_vowel = True
        else:
            prev_char_was_vowel = False

    if word.endswith("e"):
        syllables -= 1
    if syllables == 0:
        syllables = 1
    return syllables

def lix_score(text):
    """Return LIX using sentence length and the percentage of long words."""
    sentences = sent_tokenize(text)
    words = [word for word in word_tokenize(text) if any(char.isalnum() for char in word)]
    if not words:
        return 0

    long_words = [word for word in words if len(word) > 6]
    return (
        len(words) / max(len(sentences), 1)
        + 100 * len(long_words) / len(words)
    )


def run_with_timeout(func, args=(), timeout=300):
    q = Queue()
    p = Process(target=lambda q, *a: q.put(func(*a)), args=(q, *args))
    p.start()
    p.join(timeout)
    if p.is_alive():
        p.terminate()
        p.join()
        print(f"Terminated due to timeout after {timeout}s")
        return False
    return q.get() if not q.empty() else False

def format_field(field):
    if isinstance(field, dict) and 'score' in field and 'details' in field:
        return f"score: {field['score']} | details: {field['details']}"
    return field

def parse_score_details(text):
    """Parse 'score: X | details: Y' format into dict"""
    if not text or pd.isna(text):
        return {'score': '', 'details': ''}
    
    # Extract score and details using regex
    score_match = re.search(r'score:\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*(?:\||$)', text)
    details_match = re.search(r'details:\s*([\s\S]*)$', text)
    
    return {
        'score': score_match.group(1) if score_match else '',
        'details': details_match.group(1).strip() if details_match else ''
    }
