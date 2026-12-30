FROM alpine:3.22
RUN apk add --no-cache curl
COPY external-check.sh /usr/local/bin/external-check.sh
RUN chmod 755 /usr/local/bin/external-check.sh
USER 10001:10001
CMD ["/usr/local/bin/external-check.sh"]
