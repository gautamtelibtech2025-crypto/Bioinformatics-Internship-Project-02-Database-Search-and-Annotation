# Bioinformatics Internship Project 02: Database Search and Annotation

This project searches a public nucleotide database with a real DNA query, preserves the BLAST output, and interprets the best matches. It uses Python's standard library only.

## Question and query

What do public nucleotide records match a 500-base segment of the human mitochondrial **MT-CYB** gene?

`query_mt_cyb.fasta` was retrieved from [NCBI Nucleotide record NC_012920.1](https://www.ncbi.nlm.nih.gov/nuccore/NC_012920.1), bases **14747–15246** (1-based, inclusive), using [NCBI EFetch](https://www.ncbi.nlm.nih.gov/books/NBK25499/):

```text
https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=NC_012920.1&seq_start=14747&seq_stop=15246&rettype=fasta&retmode=text
```

[NCBI Gene 4519](https://www.ncbi.nlm.nih.gov/gene/4519) places MT-CYB at bases 14747–15887 of this mitochondrial reference. It describes MT-CYB as a protein coding gene associated with mitochondrial electron transport. The 500-base query is part of that gene, rather than its full length.

## Search method and parameters

The search was submitted to the [NCBI BLAST Common URL API](https://blast.ncbi.nlm.nih.gov/doc/blast-help/urlapi.html). These parameters are specified in `run_search.py` and recorded with the request ID in `search_run.txt`:

| Parameter | Value | Meaning |
| --- | --- | --- |
| `PROGRAM` | `blastn` | Compare DNA to DNA |
| `DATABASE` | `core_nt` | NCBI core nucleotide database |
| `MEGABLAST` | `on` | Search for highly similar nucleotide sequences |
| `EXPECT` | `1e-10` | E-value threshold for reported matches |
| `HITLIST_SIZE` | `20` | Retain at most 20 database sequences |

Other settings use the API defaults. The saved report identifies **BLASTN 2.18.0+** and a database of **133,840,724 sequences** at search time. Database contents and future hit ordering can change.

## Results and interpretation

The full returned report is in `blast_results.txt`. `annotation_table.csv` extracts the first five hits and their first reported alignments. All 20 hits in this run's summary had a displayed bit score of **924**, E-value of **0.0**, and maximum identity of **100%**. Each of the five tabled alignments spans **500/500 query bases**, with **500/500 identities** and no gaps. Their NCBI descriptions identify them as *Homo sapiens* mitochondrial genomes.

These are strong matches to the query's **MT-CYB region**. The five tabled records are tied on these search measures; rank 1 is simply the first hit returned, not evidence that its isolate is biologically closer than the other four. A 500-base exact match does **not** establish which isolate a separate unknown sample came from, prove the whole mitochondrial genomes are identical, or independently establish the gene's function. The gene label and function come from the cited NCBI reference annotation. BLAST's displayed `0.0` E-value means extremely small after report formatting, not a literal probability of zero.

| File | Purpose |
| --- | --- |
| `query_mt_cyb.fasta` | Public 500-base query sequence |
| `run_search.py` | Submit and retrieve the NCBI BLAST search |
| `search_run.txt` | Request ID and submitted parameters |
| `blast_results.txt` | Complete returned BLAST text report, including alignments |
| `build_annotation.py` | Extract best hits and calculate identity and query coverage |
| `annotation_table.csv` | Five annotated best matches |
| `tests/test_annotation.py` | Checks table values against the saved report |

## Run it yourself

Install Python 3.9 or later. No extra packages are required. From this repository's directory:

```sh
python --version
python build_annotation.py blast_results.txt
python -m unittest discover -s tests -v
```

The first Python command checks the installation. The second rebuilds `annotation_table.csv` from the saved BLAST report. The third runs the verification test. To submit a **new live search** using the same query and recorded settings:

```sh
python run_search.py query_mt_cyb.fasta
python build_annotation.py blast_results.txt
```

NCBI may queue the search, and its database may have changed since the included run. The saved report and table let a reviewer assess this result without rerunning BLAST. NCBI request IDs are temporary, so the committed result file is the durable record.
