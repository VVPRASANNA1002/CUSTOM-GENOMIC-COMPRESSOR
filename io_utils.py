
from Bio import SeqIO

class Record:
    def __init__(self, name, seq, qual=None):
        self.name, self.seq, self.qual = name, seq, qual

def parse_file(path):
    if path.endswith(".fastq") or path.endswith(".fq"):
        kind = "fastq"
    else:
        kind = "fasta"
    recs = []
    for rec in SeqIO.parse(path, kind):
        name, seq = rec.id, str(rec.seq)
        qual = rec.letter_annotations['phred_quality'] if kind == "fastq" else None
        recs.append(Record(name, seq, qual))
    return kind, recs
