#!/bin/sh

echo "Warte auf Kibana..."
while ! curl -s http://kibana:5601/api/status | grep -q '"state":"green"'; do
  sleep 5
done

echo "Kibana bereit, importiere Dashboards..."
curl -X POST "http://kibana:5601/api/saved_objects/_import?overwrite=true" \
  -H "kbn-xsrf: true" \
  -F file=@/dashboards/default_dashboard.ndjson

echo "Import abgeschlossen."
