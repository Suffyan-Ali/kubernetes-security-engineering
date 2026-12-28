ARG BASE=busybox:1.37.0
FROM ${BASE}
WORKDIR /app
COPY --chown=65532:65532 index.html /app/index.html
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["httpd","-f","-p","8080","-h","/app"]
