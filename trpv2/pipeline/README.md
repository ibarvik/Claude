# Building `deep.json` (family-wide TRPV alignment)

Scripts run in this order, from one working folder:

1. `list.py`: NCBI esearch/esummary for TRPV1–6 RefSeq proteins in Vertebrata, written to `summ.json`.
2. `pick.py`: keeps one protein per gene per species (NP_ first, then isoform X1, then the longest), written to `pick.json`.
3. `fetch.py`: fetches the picked sequences as FASTA into `all.fasta`.
4. Invertebrate TRPVs from UniProt: `query=xref:interpro-IPR024862 AND fragment:false AND length:[550 TO 1100] AND taxonomy_id:33208 AND NOT taxonomy_id:7742`, written to `inv.fasta`. The two files are merged with exact duplicates removed (`combo.fasta`).
5. `mafft --retree 2 --maxiterate 0 --anysymbol combo.fasta > combo.aln`
6. Columns of human TRPV2 (NP_057197.2) are kept, and sequences with more than 40% gaps there are removed.
7. `dca.py keep.pkl out.npy`: weights 1/(neighbours at ≥80% identity), mean-field DCA (pseudocount 0.5), Frobenius norm with APC.
8. `contacts.py`: minimum Cβ–Cβ distances over chains in PDB 7YEP (mouse TRPV2), mapped to human numbering. `valid.py` reports the contact precision of the top DCA pairs.

Result (December 2026): N = 4,118, Neff = 444. Of the top 50 pairs at least 6 residues apart, 34% are contacts (random pairs: 0.6%).
