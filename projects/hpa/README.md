# Escalonamento horizontal

O Deployment `web` usa o servidor de diagnóstico Traefik Whoami e define solicitações de CPU e memória. O HPA calcula a utilização em relação a essas solicitações. Use um cluster de laboratório com a API de métricas disponível.

```sh
kubectl create namespace lab-hpa
kubectl -n lab-hpa apply -f deployment.yaml
kubectl -n lab-hpa rollout status deployment/web
kubectl -n lab-hpa top pods
kubectl -n lab-hpa apply -f hpa-1.yaml
kubectl -n lab-hpa get hpa
kubectl -n lab-hpa apply -f hpa-2.yaml
kubectl -n lab-hpa describe hpa hpa-web
```

Os dois manifestos atualizam **o mesmo HPA**. O primeiro observa CPU e o segundo acrescenta memória. No segundo cenário prevalece a maior recomendação de réplicas, respeitados os limites de 1 a 10. Se as métricas estiverem indisponíveis, confira a API de métricas e os requests antes de gerar carga.

O exemplo em `kubernetes-components/deployments/hpa.yaml` é a versão avulsa com as duas métricas. Use o mesmo Deployment ou adapte o alvo.

Se criou o namespace exclusivamente para o exercício, remova-o com `kubectl delete namespace lab-hpa`.
