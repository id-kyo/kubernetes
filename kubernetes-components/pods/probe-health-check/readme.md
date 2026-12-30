# Probes HTTP no Nginx

As duas verificações consultam `/` na porta 80, servida pela imagem padrão. Elas têm consequências diferentes.

- **Readiness** sinaliza quando o Pod está pronto para receber tráfego de um Service.
- **Liveness** permite ao kubelet reiniciar um contêiner que falha repetidamente.

Aplique o manifesto com `kubectl apply -f probe-definition.yml` em um namespace de laboratório e acompanhe `kubectl describe pod probe-pod`. Experimente mudar apenas a rota de readiness para uma inexistente, recriando o Pod. Compare os campos READY e RESTARTS. Ao terminar, use `kubectl delete -f probe-definition.yml`.
