# Verificação HTTP a partir de outro Pod

O verificador faz uma requisição GET a cada 30 segundos e registra o resultado. Respostas 2xx indicam sucesso. Cada tentativa tem limite de cinco segundos. Esse observador não reinicia a aplicação.

Com um cluster local **kind**, execute o primeiro laboratório do README principal, deixando o Service `myapp` e o Pod ativos em `lab-web`. Nesta pasta, rode:

```sh
docker build -f external-probe.dockerfile -t external-check:lab .
kind load docker-image external-check:lab
kubectl -n lab-web apply -f probe-external.yaml
kubectl -n lab-web logs -f deployment/external-check
```

O manifesto exige uma imagem já carregada no nó. Se o cluster tiver um nome personalizado, passe `--name` ao comando de carregamento. O endereço `http://myapp/` usa o DNS do namespace. Para experimentar outra rota da sua aplicação, altere `SERVICE_URL`.

Interrompa a leitura com Ctrl+C. Remova o verificador com `kubectl -n lab-web delete -f probe-external.yaml`.
