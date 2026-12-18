## Tartalmazott erőforrások
- `nginx-frontend` Deployment, NodePort Service és ConfigMap
- `python-backend` Deployment, ClusterIP Service és HPA
- `python-load-generator` Deployment és ConfigMap

## Használat
Validálás és renderelés:
`helm lint ./helm/gmezgsHW`

`helm template webapp ./helm/gmezgsHW --namespace gmezgs`

Telepítés és frissítés:
`./deploy.sh`

Állapot ellenőrzése:
`helm list -n gmezgs`

`helm status webapp -n gmezgs`

Eltávolítás:
`helm uninstall webapp -n gmezgs`

## Konfiguráció (values.yaml)
A főbb paraméterek a values.yaml-ben állíthatók:
- Python backend: Docker image és tag, kezdő replikaszám, CPU és memória requests/limits
- HPA: minimum és maximum replikaszám (2–5), cél CPU-kihasználtság (50%)
- Nginx frontend: replikaszám, NodePort szám, CPU és memória requests/limits
- Load generator: replikaszám, CPU és memória requests/limits, terhelési paraméterek (REQUEST_INTERVAL, COMPUTE_DURATION, CONCURRENT_REQUESTS)