# Traefik com Gateway API · uma implantação gradual

Como testar a próxima versão de um serviço sem enviar todos os usuários para ela? Este laboratório usa duas implantações independentes do **Traefik Whoami**. Ambas usam a mesma imagem de diagnóstico. O nome do Pod mostra qual delas respondeu. O **Traefik Proxy** recebe as requisições e decide para onde encaminhá-las.

```mermaid
flowchart LR
  client["curl · entrega.test"] --> proxy["Traefik Proxy"]
  proxy --> route["HTTPRoute entrega"]
  route -->|"90%"| a["stable-echo"]
  route -->|"10%"| b["preview-echo"]
  route -->|"X-Preview: true"| b
```

| Modo | Requisição comum | Com `X-Preview: true` |
| --- | --- | --- |
| [Base](base/) | 100% estável | 100% estável |
| [Canário](canary/) | Pesos 90 e 10 | Somente candidata |
| Retorno à base | 100% estável | 100% estável |

Os pesos representam proporções, sem garantia de uma sequência exata. O cabeçalho é uma conveniência de teste e não autentica usuários. O Whoami exibe dados da requisição. Não envie tokens, cookies pessoais ou dados reais.

## 1. Comparar sem cluster

Execute os comandos desta página **na raiz** do repositório. A validação local usa kubectl, Helm, Python 3 e PyYAML.

```sh
kubectl kustomize projects/traefik/base
kubectl kustomize projects/traefik/canary
python3 scripts/check.py
```

O Kustomize reutiliza [um único workload](workload/) para criar os canais [stable](stable/) e [preview](preview/). Cada Service seleciona só os Pods do seu canal. O canário substitui apenas as regras do HTTPRoute. Compare a saída e procure `backendRefs`.

## 2. Preparar um cluster descartável

Os exemplos foram validados localmente com os esquemas do Kubernetes 1.35 e da Gateway API 1.7.0 e renderizados com Helm 4 e o chart Traefik 43.4.0. Use um cluster local **novo**, sem outro controlador Traefik. A instalação de CRDs, políticas de admissão e classes tem escopo de cluster. Se já usa um ambiente compartilhado, fique na validação local ou crie um cluster separado.

```sh
kubectl config current-context
kubectl create namespace lab-traefik
kubectl apply --server-side -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.0/standard-install.yaml
kubectl wait --for=condition=Established --timeout=120s \
  crd/gatewayclasses.gateway.networking.k8s.io \
  crd/gateways.gateway.networking.k8s.io \
  crd/httproutes.gateway.networking.k8s.io
helm upgrade --install traefik traefik --repo https://traefik.github.io/charts \
  --version 43.4.0 --namespace lab-traefik --skip-crds \
  --values projects/traefik/controller.yaml --wait
kubectl -n lab-traefik apply -k projects/traefik/base
kubectl -n lab-traefik rollout status deploy/stable-echo
kubectl -n lab-traefik rollout status deploy/preview-echo
kubectl -n lab-traefik describe httproute entrega
kubectl -n lab-traefik port-forward svc/traefik 8080:80
```

O [controlador](controller.yaml) observa o namespace do exercício e não assume a classe de Ingress padrão. O Service é ClusterIP. A porta 80 do Service chega à entrada `web` na porta 8000, a mesma do listener do Gateway. Não é necessário provisionar um balanceador externo.

## 3. Testar e reverter

Mantenha o encaminhamento aberto e use outro terminal para testar a rota.

```sh
curl -fsS -H 'Host: entrega.test' http://127.0.0.1:8080/
kubectl -n lab-traefik apply -k projects/traefik/canary
kubectl -n lab-traefik describe httproute entrega
curl -fsS -H 'Host: entrega.test' -H 'X-Preview: true' http://127.0.0.1:8080/
```

A primeira resposta deve incluir `Hostname: stable-echo-…`. Após a reconciliação da rota, o segundo pedido deve mostrar `preview-echo-…`. A amostra de 100 requisições a seguir mostra a distribuição do tráfego comum.

```sh
for i in $(seq 1 100); do
  curl -fsS -H 'Host: entrega.test' http://127.0.0.1:8080/ || break
done | awk '/^Hostname:/ {split($2, parts, "-"); print parts[1]}' | sort | uniq -c
```

Para reverter, rode `kubectl -n lab-traefik apply -k projects/traefik/base` e repita a chamada com cabeçalho. A candidata continua disponível internamente, mas deixa de receber tráfego pela rota.

Se receber HTTP 404, confira o cabeçalho `Host` e as condições `Accepted` e `ResolvedRefs` do HTTPRoute. Em caso de 503, verifique os Pods prontos e `kubectl -n lab-traefik get endpointslices`.

## 4. Alternativa com Ingress e Helm

O mesmo controlador atende ao chart de [escalonamento](../helm/hpa-deployment/) via Ingress v1 em outro hostname. O HPA é opcional e requer métricas.

```sh
helm upgrade --install escala projects/helm/hpa-deployment -n lab-traefik --set ingress.enabled=true --wait
curl -fsS -H 'Host: autoscale.test' http://127.0.0.1:8080/
helm uninstall escala -n lab-traefik
```

## 5. Encerrar

Interrompa o encaminhamento com Ctrl+C. Remova os recursos do exercício. Só apague o namespace se foi criado exclusivamente para o laboratório.

```sh
kubectl -n lab-traefik delete -k projects/traefik/base
helm uninstall traefik -n lab-traefik
kubectl delete namespace lab-traefik
```

O pacote da Gateway API permanece no cluster. Descarte o cluster local para removê-lo sem afetar instalações compartilhadas.

[Traefik e Gateway API](https://doc.traefik.io/traefik/reference/install-configuration/providers/kubernetes/kubernetes-gateway/) · [Distribuição de tráfego](https://gateway-api.sigs.k8s.io/guides/traffic-splitting/) · [Whoami](https://github.com/traefik/whoami)
