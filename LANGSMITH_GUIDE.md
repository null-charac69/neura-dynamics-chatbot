"""
LangSmith Integration and Evaluation Guide

This document provides comprehensive instructions for using LangSmith
with the Neura Dynamics pipeline.
"""

# LangSmith Setup Guide

## Overview

LangSmith is a platform for monitoring, evaluating, and debugging LLM applications.
The Neura Dynamics pipeline integrates LangSmith for:
- Tracing all LLM calls
- Logging evaluations
- Monitoring performance
- Analyzing response quality

## 1. Getting Started with LangSmith

### 1.1 Account Creation

1. Visit [smith.langchain.com](https://smith.langchain.com)
2. Sign up for a free account
3. Create or select a workspace

### 1.2 Project Setup

1. Create a new project named "neura-dynamics"
2. Copy your API key from settings
3. Add to `.env` file:
   ```
   LANGSMITH_API_KEY=your_key_here
   ```

### 1.3 Enable LangSmith

```python
from src.config import settings

# LangSmith is enabled by default if API key is provided
print(settings.langsmith_enabled)  # True if API key configured
```

## 2. Evaluation Metrics

### 2.1 LLM Response Evaluation

The system tracks:
- Response length
- Response completeness (>50 chars)
- Response relevance
- Context availability
- Processing status

Example:
```python
from src.langsmith_evaluator import LangSmithEvaluator

evaluator = LangSmithEvaluator()

metrics = evaluator.evaluate_llm_response(
    query="What's the weather?",
    response="It's sunny and 20°C",
    context="Weather data"
)

# Metrics include:
# - timestamp
# - query_length
# - response_length
# - response_provided
# - response_completeness
# - response_relevance
# - context_available
```

### 2.2 Retrieval Evaluation

Track document retrieval quality:
```python
metrics = evaluator.evaluate_retrieval(
    query="What is AI?",
    retrieved_docs=["Doc1", "Doc2", "Doc3"],
    relevance_scores=[0.95, 0.87, 0.72]
)

# Metrics include:
# - documents_retrieved
# - avg_doc_length
# - avg_relevance_score
# - min/max relevance scores
```

### 2.3 Weather API Evaluation

Monitor weather fetch operations:
```python
metrics = evaluator.evaluate_weather_fetch(
    city="London",
    weather_data=weather_dict,
    error=None
)

# Metrics include:
# - success
# - error
# - temperature
# - description
```

## 3. Accessing Logs

### 3.1 Via LangSmith Dashboard

1. Log in to [smith.langchain.com](https://smith.langchain.com)
2. Select "neura-dynamics" project
3. View traces organized by:
   - Run type (agent, evaluator, tool)
   - Timestamp
   - Status

### 3.2 Trace Structure

Each trace includes:
- **Inputs**: Query and parameters
- **Outputs**: Response and metadata
- **Duration**: Processing time
- **Status**: Success/failure
- **Error**: If applicable

## 4. LangSmith Features

### 4.1 Tracing Chains

All LLM calls are traced:
```
┌─────────────────────────────┐
│ Agent Run                   │
├─────────────────────────────┤
│ ├─ Decide Source            │
│ ├─ Weather Fetch (tool)     │
│ ├─ LLM Process (chain)      │
│ └─ Evaluation (evaluator)   │
└─────────────────────────────┘
```

### 4.2 Performance Monitoring

- Response latency
- Token usage
- Error rates
- Success metrics

### 4.3 Evaluation Scoring

Create custom evaluators:
```python
# Responses are automatically scored on:
# - Relevance: Does it answer the question?
# - Completeness: Is it thorough?
# - Accuracy: Is the information correct?
```

## 5. Exporting Results

### 5.1 Export to JSON

```python
queries = ["Query1", "Query2"]
results = [result1, result2]

evaluator.export_evaluation_report(
    queries,
    results,
    "logs/evaluation_report.json"
)
```

### 5.2 Export CSV

The JSON report can be converted to CSV:
```bash
python -c "
import json
import csv

with open('logs/evaluation_report.json') as f:
    data = json.load(f)

# Convert and export
"
```

## 6. Best Practices

### 6.1 Effective Tracing

- Use descriptive run names
- Include context in metadata
- Tag runs with categories
- Monitor error patterns

### 6.2 Evaluation Standards

- Define clear success criteria
- Track multiple metrics
- Compare across models
- Establish baselines

### 6.3 Performance Optimization

- Monitor latency trends
- Identify bottlenecks
- Optimize chunk sizes
- Cache embeddings

## 7. Advanced Features

### 7.1 Custom Metrics

Add custom evaluations:
```python
def custom_evaluator(query, response):
    return {
        "custom_score": calculate_score(response),
        "custom_metric": extract_metric(response)
    }
```

### 7.2 Filtering and Analysis

```python
# Filter traces in LangSmith dashboard:
# - By date range
# - By status
# - By run type
# - By performance
```

### 7.3 Comparison

- Compare different models
- A/B test prompts
- Evaluate versions
- Track improvements

## 8. Troubleshooting

### 8.1 No Traces Appearing

```python
# Check if LangSmith is enabled
from src.config import settings
print(settings.langsmith_enabled)
print(settings.langsmith_api_key)

# Verify project name
print(settings.langsmith_project)
```

### 8.2 Authentication Error

```bash
# Verify API key
export LANGSMITH_API_KEY=your_key
python -c "from langsmith import Client; print(Client().list_runs())"
```

### 8.3 Missing Traces

- Ensure LLM calls use the LangChain wrapper
- Verify error handling doesn't suppress traces
- Check network connectivity

## 9. Example Workflow

```python
from src.agent import AIAgent
from src.langsmith_evaluator import LangSmithEvaluator

# Initialize
agent = AIAgent()
evaluator = LangSmithEvaluator()

# Process queries
queries = ["Query 1", "Query 2"]
results = []

for query in queries:
    # Process
    result = agent.process(query)
    
    # Evaluate
    evaluation = evaluator.evaluate_llm_response(
        query,
        result.get("llm_response", ""),
        result.get("document_context", [""])[0]
    )
    
    results.append(evaluation)

# Export report
evaluator.export_evaluation_report(queries, results)

# View in LangSmith dashboard
# 1. Go to smith.langchain.com
# 2. Select neura-dynamics project
# 3. View all traces and metrics
```

## 10. Accessing Reports

### Reports Location

- **JSON Report**: `logs/evaluation_report.json`
- **Traces**: LangSmith Dashboard
- **Metrics**: Real-time monitoring

### Report Contents

```json
{
  "timestamp": "2024-01-01T12:00:00",
  "total_queries": 5,
  "results": [
    {
      "query": "Question",
      "response_length": 250,
      "response_provided": true,
      "response_completeness": true
    }
  ],
  "summary": {
    "avg_response_length": 225,
    "success_rate": 1.0
  }
}
```

## 11. Screenshots and Logging

The LangSmith dashboard provides:
- Real-time traces visualization
- Error and warning logs
- Performance metrics graphs
- Response samples

To take screenshots:
1. Navigate to a trace in LangSmith
2. Use browser's screenshot tool
3. Save for documentation

## 12. Integration with CI/CD

Add to GitHub Actions:
```yaml
- name: Export LangSmith reports
  run: python -c "
    from src.langsmith_evaluator import LangSmithEvaluator
    evaluator = LangSmithEvaluator()
    # Export reports
  "
```

## Additional Resources

- [LangSmith Docs](https://docs.smith.langchain.com/)
- [LangSmith API](https://docs.smith.langchain.com/reference/api)
- [LangChain Integration](https://python.langchain.com/docs/langsmith/)

---

For questions or issues, refer to the main README.md or LangSmith documentation.
