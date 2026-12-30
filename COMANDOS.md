# Consultas e exercícios com kubectl

Confira `kubectl config current-context` antes de alterar recursos. Use um namespace novo em um cluster de estudos e execute na raiz.

## Pod e Deployment por comando

```sh
kubectl create namespace lab-controladores
kubectl -n lab-controladores run resposta --image=traefik/whoami:v1.12.0
kubectl -n lab-controladores create deployment web --image=traefik/whoami:v1.12.0
kubectl -n lab-controladores get deployments,rs,pods -o wide
```

O Deployment mantém um ReplicaSet, que mantém os Pods. O Pod avulso não tem um controlador que o recrie.

## ReplicaSet e ReplicationController

```sh
kubectl -n lab-controladores apply -f kubernetes-components/replicasets/replicaset.yml
kubectl -n lab-controladores scale replicaset/myapp-replicaset --replicas=6
kubectl -n lab-controladores get pods -l controller=rs
kubectl -n lab-controladores apply -f kubernetes-components/replication-controller/rc-definition.yml
kubectl -n lab-controladores get rc,rs
```

O ReplicationController é um exemplo legado para comparação. Os seletores separam os Pods de cada controlador. Observe que um novo `apply` do manifesto do ReplicaSet restaura as três réplicas declaradas.

## Service

```sh
kubectl -n lab-controladores apply -f kubernetes-components/services/service-definition-node-port.yml
kubectl -n lab-controladores get svc myapp-nodeport
kubectl -n lab-controladores get endpointslices -l kubernetes.io/service-name=myapp-nodeport
```

O NodePort publica a porta 30008 no nó. O seletor do Service abrange os Pods de ambos os exemplos com `app=myapp` e `type=front-end`. Para encerrar, use `kubectl delete namespace lab-controladores` somente se o namespace for exclusivo deste exercício.
