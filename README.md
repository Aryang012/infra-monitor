# infra-monitor

Lightweight Kubernetes health collection and alerting toolkit. It gathers node and pod state from the in-cluster or local kubeconfig API, scores basic health signals, and can route findings to Slack.

## Requirements

- Python 3.10+
- Access to a Kubernetes cluster (`KUBECONFIG` or in-cluster service account)

## Install

```bash
pip install -r requirements.txt
pip install -e .
```

(Run `pip install -e .` after adding a minimal `pyproject.toml` if you want an editable install; otherwise run with `python -m infra_monitor`.)

## Usage

```bash
# Collect snapshots (JSON to stdout by default)
python -m infra_monitor collect --output -

# Analyze last collection from stdin (or use --file)
python -m infra_monitor analyze --file snapshot.json

# Full pipeline: collect → analyze → optional Slack
python -m infra_monitor run --slack-webhook-url "$SLACK_WEBHOOK_URL"
```

## Configuration

- Use standard kubeconfig resolution (e.g. `KUBECONFIG`, `~/.kube/config`).
- Slack: pass `--slack-webhook-url` or set environment variable `INFRA_MONITOR_SLACK_WEBHOOK_URL`.

## License

See [LICENSE](LICENSE).
