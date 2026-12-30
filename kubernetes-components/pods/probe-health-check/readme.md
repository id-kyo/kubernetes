# Probes HTTP no Whoami

Como tirar um Pod de serviço temporariamente sem reiniciar o processo? O [Whoami](https://github.com/traefik/whoami#health) permite controlar o código HTTP de `/health` com uma requisição POST. Neste exercício, as duas verificações usam a porta `http` (8080) e consultam caminhos diferentes.

- **Readiness** consulta `/health`. Duas falhas consecutivas tiram o Pod do conjunto de destinos prontos para receber tráfego.
- **Liveness** consulta `/`. Enquanto o processo continuar respondendo nesse caminho, a falha de readiness não provoca um reinício.

Na pasta deste exemplo, use um cluster de estudos e um namespace novo.

```sh
kubectl config current-context
kubectl create namespace lab-probes
kubectl -n lab-probes apply -f probe-definition.yml
kubectl -n lab-probes wait --for=condition=Ready pod/probe-pod --timeout=120s
kubectl -n lab-probes port-forward pod/probe-pod 8080:8080
```

Em outro terminal, simule a indisponibilidade e depois recupere o Pod.

```sh
curl -sS -d '503' http://127.0.0.1:8080/health
kubectl -n lab-probes wait --for=condition=Ready=false pod/probe-pod --timeout=30s
kubectl -n lab-probes get pod probe-pod
curl -sS -d '200' http://127.0.0.1:8080/health
kubectl -n lab-probes wait --for=condition=Ready pod/probe-pod --timeout=30s
kubectl -n lab-probes get pod probe-pod
```

Compare as colunas `READY` e `RESTARTS`. A primeira deve passar de `0/1` para `1/1` e a segunda deve permanecer igual. O encaminhamento direto ao Pod permite restaurar a resposta mesmo quando ele está indisponível para um Service.

Encerre o encaminhamento com Ctrl+C e remova o namespace criado para o exercício com `kubectl delete namespace lab-probes`. Mantenha esse endpoint de diagnóstico restrito ao laboratório.
