# Specification: OGC LLM Router (v0.1.0)

## Overview
A lightweight, open-source HTTP gateway that routes chat completion requests across multiple LLM providers with deterministic fallback, bounded retries, and structured latency/cost telemetry.

## Core Requirements
- Expose `POST /v1/chat` accepting a normalized JSON payload.
- Attempt providers sequentially based on `PROVIDER_PRIORITY` or per-request `fallback_order`.
- Skip unconfigured providers automatically.
- Retry transient failures (`429`, `500`, `502`, `503`, `504`, network timeouts).
- Log structured JSON per request (`request_id`, `provider_used`, `model`, `latency_ms`, `attempts`, `estimated_cost_usd`).
