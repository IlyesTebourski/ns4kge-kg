# Juge LLM des configurations

Juge : openai/gpt-6.2-sol (effort ['high']) ; 214 articles jugés, 0 en erreur ; coût 4.72 $.
Canaris attrapés : 212/214 (2 jugés invérifiables, aucun accepté)
Mesures sur 204 articles hors développement.

| run | configurations | confirmées % | mal placées % | hallucinées % | invérifiables % |
|---|---:|---:|---:|---:|---:|
| opus-5-5 | 8656 | 97.7 | 0.7 | 0.0 | 1.5 |
| deepseek-v4-pro-0813 | 8691 | 97.2 | 0.7 | 0.0 | 2.0 |
| gemma-4-31b | 8467 | 97.0 | 2.7 | 0.0 | 0.3 |

| extraites par | configurations | confirmées % | mal placées % | hallucinées % | invérifiables % |
|---|---:|---:|---:|---:|---:|
| 1 LLM | 4434 | 89.3 | 6.0 | 0.0 | 4.7 |
| 2 LLM | 2407 | 96.0 | 1.7 | 0.0 | 2.2 |
| 3 LLM | 5522 | 99.9 | 0.0 | 0.0 | 0.1 |
