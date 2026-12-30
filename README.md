# Kubernetes na prática

Manifests e exercícios de operação, do primeiro Pod até o escalonamento horizontal com Helm. Cada exercício pode ser executado separadamente.

## Primeiro laboratório · do Service ao Pod

Use `kubectl` com um cluster local, como kind ou Minikube. Na raiz, confira o contexto e crie um namespace exclusivo.

```sh
kubectl config current-context
kubectl create namespace lab-web
kubectl -n lab-web apply -f kubernetes-components/pods/pod-definition.yml
kubectl -n lab-web wait --for=condition=Ready pod/myapp-pod --timeout=120s
kubectl -n lab-web apply -f kubernetes-components/services/service-definition-cluster-ip.yml
kubectl -n lab-web get endpointslices -l kubernetes.io/service-name=myapp
kubectl -n lab-web port-forward service/myapp 8080:80
```

Acesse `http://127.0.0.1:8080` em outro terminal. A resposta do Whoami deve incluir `Hostname: myapp-pod`. Se o Service não encontrar o Pod, compare `spec.selector` com os rótulos de `kubectl -n lab-web get pods --show-labels`.

Encerre o encaminhamento com Ctrl+C. Mantenha o namespace para o verificador HTTP ou remova o laboratório com `kubectl delete namespace lab-web`.

## Próximos exercícios

| Objetivo | Material |
| --- | --- |
| Comparar Pod, ReplicaSet, ReplicationController e Deployment | [Comandos e exemplos](COMANDOS.md) |
| Entender ClusterIP, NodePort e LoadBalancer | [Serviços](kubernetes-components/services/) |
| Distinguir disponibilidade e reinício | [Probes HTTP do Whoami](kubernetes-components/pods/probe-health-check/) |
| Consultar o Service a partir de outro Pod | [Verificador com curl e kind](projects/external-probe/) |
| Comparar CPU com CPU + memória | [Escalonamento horizontal](projects/hpa/) |
| Renderizar uma aplicação configurável | [Chart Helm](projects/helm/hpa-deployment/) |

Use apenas os arquivos do exercício escolhido. O manifesto de LoadBalancer pode gerar custos em nuvem. O arquivo `kubernetes-components/deployments/components.yaml` é uma referência histórica do Metrics Server com permissões de cluster. Não faz parte do primeiro laboratório. Para o HPA, prefira o complemento de métricas da sua distribuição.

## Helm sem cluster

```sh
chart=projects/helm/hpa-deployment
helm lint "$chart"
helm template estudo "$chart" --set autoscaling.enabled=true
```

Compare a saída com e sem `--set autoscaling.enabled=true`. Com o HPA ativo, o Deployment omite `spec.replicas` para o controlador ajustar a quantidade de Pods.

## Validação local

Rode `python3 scripts/check.py` com Python 3, PyYAML e Helm. O verificador compara rótulos e seletores, verifica os alvos dos HPAs e testa o chart em dois modos. Ele não envia manifestos ao cluster.

[Documentação do Kubernetes](https://kubernetes.io/docs/home/) · [Outros laboratórios](https://github.com/id-kyo)
