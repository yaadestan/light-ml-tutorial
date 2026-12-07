"""Chapter 01, part B: probability, Bayes on SMS spam, sigmoid and log-odds, n-grams."""
import numpy as np

from ch01_common import load_sms

sms = load_sms()
n = len(sms)
spam = sms["y"] == 1
free = sms["text"].str.contains("free", case=False)

print("--- events and probability ---")
p_spam = spam.mean()
print(f"messages={n}  P(spam)={p_spam:.4f}")
p_free = free.mean()
print(f"P(contains 'free')={p_free:.4f}")

print("\n--- conditional probability: P(A | B) = P(A and B) / P(B) ---")
p_free_given_spam = (free & spam).sum() / spam.sum()
p_free_given_ham = (free & ~spam).sum() / (~spam).sum()
print(f"P(free | spam)={p_free_given_spam:.4f}   P(free | ham)={p_free_given_ham:.4f}")
direct = (free & spam).sum() / free.sum()
print(f"P(spam | free) counted directly = {direct:.4f}")

print("\n--- Bayes: flip the condition ---")
bayes = p_free_given_spam * p_spam / p_free
print(f"P(spam | free) = P(free|spam) * P(spam) / P(free) = {bayes:.4f}")
print("with a bigger prior (half of traffic is spam), the same word means more:")
prior2 = 0.5
post2 = p_free_given_spam * prior2 / (p_free_given_spam * prior2 + p_free_given_ham * (1 - prior2))
print(f"P(spam | free, prior=0.5) = {post2:.4f}")

print("\n--- independence: P(A and B) == P(A) * P(B) ? ---")
call = sms["text"].str.contains("call", case=False)
print(f"P(free and call)={(free & call).mean():.4f} vs P(free)*P(call)={free.mean() * call.mean():.4f}")
print("(not equal -> the two words are not independent; Naive Bayes pretends they are)")

print("\n--- sigmoid and log-odds ---")
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

for z in [-6, -2, 0, 2, 6]:
    print(f"z={z:>3}  sigmoid={sigmoid(z):.4f}")
for p in [0.01, 0.5, 0.9, 0.99]:
    odds = p / (1 - p)
    print(f"p={p:<5} odds={odds:8.3f} log-odds={np.log(odds):7.3f}  back={sigmoid(np.log(odds)):.2f}")

print("\n--- a logistic model by hand: score = bias + sum(weight * feature) ---")
w = {"free": 2.5, "call": 0.8}
bias = -3.0
for has_free, has_call in [(0, 0), (1, 0), (1, 1)]:
    z = bias + w["free"] * has_free + w["call"] * has_call
    print(f"free={has_free} call={has_call} -> z={z:+.1f} -> P(spam)={sigmoid(z):.3f}")
