"""RBI MPC Sentiment Tracker
Analyzes RBI Monetary Policy Committee meeting minutes to classify rate direction.
Uses lexicon-based and rule-based NLP to score hawkish/dovish sentiment.
"""
import pandas as pd
import numpy as np
from typing import List, Tuple
from datetime import datetime

# Hawkish (rate hike) vs Dovish (rate cut) lexicon for monetary policy
HAWKISH_TERMS = [
    'inflation', 'inflationary', 'price stability', 'upside risk', 'supply shock',
    'overheating', 'tightening', 'restrictive', 'withdrawal', 'vigilant',
    'remain focused on', 'core inflation', 'demand pull', 'stickiness'
]

DOVISH_TERMS = [
    'growth', 'accommodative', 'support', 'easing', 'downside risk', 'slowdown',
    'stimulus', 'recovery', 'slack', 'output gap', 'neutral', 'pause', 'hold',
    'uncertainty', 'global headwinds', 'monsoon'
]


def compute_mpc_sentiment(minutes_text: str) -> dict:
    """Score MPC minutes text for hawkish/dovish stance."""
    text_lower = minutes_text.lower()
    hawkish_score = sum(1 for term in HAWKISH_TERMS if term in text_lower)
    dovish_score = sum(1 for term in DOVISH_TERMS if term in text_lower)
    total = hawkish_score + dovish_score
    if total == 0:
        net_score = 0.0
    else:
        net_score = (hawkish_score - dovish_score) / total
    if net_score > 0.2:
        stance = 'Hawkish'
        rate_signal = 'Hike'
    elif net_score < -0.2:
        stance = 'Dovish'
        rate_signal = 'Cut'
    else:
        stance = 'Neutral'
        rate_signal = 'Hold'
    return {
        'hawkish_score': hawkish_score,
        'dovish_score': dovish_score,
        'net_sentiment': round(net_score, 3),
        'mpc_stance': stance,
        'rate_signal': rate_signal,
    }


def build_mpc_timeline(mpc_data: List[dict]) -> pd.DataFrame:
    """Build sentiment timeline from list of MPC meeting records."""
    results = []
    for record in mpc_data:
        sentiment = compute_mpc_sentiment(record['minutes_excerpt'])
        results.append({
            'meeting_date': record['date'],
            'repo_rate_before': record['repo_rate'],
            'actual_decision': record['decision'],
            **sentiment,
            'signal_correct': sentiment['rate_signal'] == record['decision']
        })
    df = pd.DataFrame(results)
    accuracy = df['signal_correct'].mean() * 100
    print(f"\n=== RBI MPC Sentiment Analysis ===")
    print(f"Meetings analyzed: {len(df)}")
    print(f"Signal accuracy: {accuracy:.1f}%")
    print(f"Stance distribution: {df['mpc_stance'].value_counts().to_dict()}")
    return df


# Sample MPC meeting data (2022-2023 RBI tightening cycle)
SAMPLE_MPC_DATA = [
    {'date': '2022-06-08', 'repo_rate': 4.40, 'decision': 'Hike',
     'minutes_excerpt': 'MPC remained focused on withdrawal of accommodation to ensure inflation remains within target. Significant upside risks to inflation from supply shocks and global commodity prices.'},
    {'date': '2022-08-05', 'repo_rate': 4.90, 'decision': 'Hike',
     'minutes_excerpt': 'Inflation remains uncomfortably high with core inflation stickiness. Policy needs to be vigilant with further tightening to ensure price stability.'},
    {'date': '2022-09-30', 'repo_rate': 5.40, 'decision': 'Hike',
     'minutes_excerpt': 'Global headwinds and uncertain growth outlook persist. Inflation trajectory shows some moderation but upside risks remain from demand pull pressures.'},
    {'date': '2023-02-08', 'repo_rate': 6.25, 'decision': 'Hike',
     'minutes_excerpt': 'MPC voted to remain focused on withdrawal of accommodation. Inflation expected to moderate but core inflation stickiness requires continued vigilant stance.'},
    {'date': '2023-04-06', 'repo_rate': 6.50, 'decision': 'Hold',
     'minutes_excerpt': 'MPC decided to take a pause to assess the impact of previous rate hikes. Growth-inflation dynamics require careful monitoring with neutral policy stance.'},
    {'date': '2023-10-06', 'repo_rate': 6.50, 'decision': 'Hold',
     'minutes_excerpt': 'Domestic growth remains resilient. MPC on pause to support recovery while monitoring inflation. Uncertainty from global headwinds warrants cautious neutral approach.'},
]


if __name__ == '__main__':
    df = build_mpc_timeline(SAMPLE_MPC_DATA)
    print(df[['meeting_date', 'mpc_stance', 'rate_signal', 'actual_decision', 'signal_correct']].to_string(index=False))
    df.to_csv('../data/mpc_sentiment_timeline.csv', index=False)
