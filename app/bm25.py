"""Small dependency-free BM25 implementation (Okapi BM25)."""
import math
from collections import Counter

class BM25Okapi:
    def __init__(self, corpus, k1=1.5, b=0.75):
        self.corpus=corpus; self.k1=k1; self.b=b
        self.doc_len=[len(x) for x in corpus]
        self.avgdl=sum(self.doc_len)/max(1,len(self.doc_len))
        self.doc_freq=Counter()
        for doc in corpus: self.doc_freq.update(set(doc))
        self.idf={term: math.log(1+(len(corpus)-freq+0.5)/(freq+0.5)) for term,freq in self.doc_freq.items()}
        self.term_freq=[Counter(doc) for doc in corpus]
    def get_scores(self, query):
        scores=[]
        for i,tf in enumerate(self.term_freq):
            score=0.0; dl=self.doc_len[i]
            for term in query:
                if term not in tf: continue
                freq=tf[term]; denom=freq+self.k1*(1-self.b+self.b*dl/max(1,self.avgdl))
                score += self.idf.get(term,0)*freq*(self.k1+1)/denom
            scores.append(score)
        return scores
