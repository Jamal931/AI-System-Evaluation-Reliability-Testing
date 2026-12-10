import urllib.request
import urllib.parse
import json
import xml.etree.ElementTree as ET
import sys
import os

def fetch_pubmed_clinical_trials(output_path="corpus_pubmed_trials.json", target_count=120):
    """
    Fetches real clinical trial abstracts from NCBI PubMed E-utilities API.
    Zero API keys required. 100% public NIH open-access medical literature.
    """
    print(f"📡 Querying NCBI PubMed for {target_count} authentic clinical trials...")
    
    # Query: clinical trials in Type 2 Diabetes, Oncology, and Cardiovascular Health
    query = "clinical trial[pt] AND (diabetes OR oncology OR hypertension) AND hasabstract[text]"
    encoded_query = urllib.parse.quote(query)
    
    esearch_url = (
        f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
        f"db=pubmed&term={encoded_query}&retmax={target_count}&sort=pub_date&retmode=json"
    )
    
    headers = {"User-Agent": "CPSC352_Capstone_Student/1.0 (cpsc352@trincoll.edu)"}
    req = urllib.request.Request(esearch_url, headers=headers)
    
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            id_list = data["esearchresult"]["idlist"]
    except Exception as e:
        print(f"❌ Failed to query PubMed search API: {e}")
        return False

    print(f"✅ Found {len(id_list)} trial IDs. Fetching full XML abstracts...")
    
    # E-fetch in chunks of 50 to avoid URL length limits
    corpus = []
    chunk_size = 50
    for chunk_start in range(0, len(id_list), chunk_size):
        chunk_ids = id_list[chunk_start:chunk_start + chunk_size]
        efetch_url = (
            f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
            f"db=pubmed&id={','.join(chunk_ids)}&retmode=xml"
        )
        fetch_req = urllib.request.Request(efetch_url, headers=headers)
        try:
            with urllib.request.urlopen(fetch_req, timeout=25) as resp:
                xml_data = resp.read()
                root = ET.fromstring(xml_data)
                
                for article in root.findall(".//PubmedArticle"):
                    pmid = article.findtext(".//PMID") or f"PMID_UNKNOWN_{len(corpus)}"
                    title = article.findtext(".//ArticleTitle") or "Clinical Trial Abstract"
                    
                    # Extract structured or unstructured abstract parts
                    abstract_parts = []
                    for elem in article.findall(".//AbstractText"):
                        label = elem.get("Label")
                        text_part = elem.text or ""
                        if label:
                            abstract_parts.append(f"{label}: {text_part}")
                        else:
                            abstract_parts.append(text_part)
                    
                    full_abstract = "\n\n".join(abstract_parts).strip()
                    
                    # Also include journal and publication year metadata
                    journal = article.findtext(".//Journal/Title") or "Medical Journal"
                    pub_year = article.findtext(".//JournalIssue/PubDate/Year") or "2024"
                    
                    doc_text = f"Title: {title}\nPMID: {pmid}\nJournal: {journal} ({pub_year})\n\nAbstract:\n{full_abstract}"
                    
                    if len(doc_text.split()) >= 60:
                        corpus.append({
                            "doc_id": f"PMID_{pmid}",
                            "title": title[:100],
                            "text": doc_text
                        })
        except Exception as e:
            print(f"⚠️ Error fetching chunk: {e}")
            continue

    total_words = sum(len(d["text"].split()) for d in corpus)
    print(f"💾 Saving {len(corpus)} records ({total_words:,} total words) to '{output_path}'...")
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(corpus, f, indent=2)
        
    print(f"🎉 Success! Project B corpus ready at '{output_path}'.")
    return True

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "corpus.json"
    fetch_pubmed_clinical_trials(out, target_count=120)
