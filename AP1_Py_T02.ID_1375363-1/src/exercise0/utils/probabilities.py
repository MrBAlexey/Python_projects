"""Probabilities: Золотое сечение"""
import math
from typing import List

def golden_ratio_prob(n_words: int) -> List[float]:
    """ExamSimulator.golden_ratio_prob: Вероятности по φ"""
    if n_words == 0: 
        return [1.0]
    
    phi = (1 + math.sqrt(5)) / 2
    probs = [1/phi] * n_words
    
    for i in range(1, n_words):
        probs[i] = probs[i-1] / phi
    
    total = sum(probs)
    return [p/total for p in probs]
