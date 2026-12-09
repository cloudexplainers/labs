FROM ubuntu:24.04 AS base
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends \
    ca-certificates curl iproute2 procps python3 sudo strace \
    && rm -rf /var/lib/apt/lists/*
RUN useradd -m -s /bin/bash dev && echo "dev ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/dev

FROM base AS apache
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends \
    apache2 php8.3 libapache2-mod-php8.3 php8.3-fpm \
    && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /var/www/site/a/b/c /var/www/site/api && \
    python3 -c 'print("<!doctype html><html><head><title>App</title></head><body><h1>Cloud App</h1>" + "<p>Static content block for web server benchmark testing.</p>\n"*250 + "</body></html>")' > /var/www/site/index.html && \
    cp /var/www/site/index.html /var/www/site/a/b/c/page.html && \
    printf '<?php\nheader("Content-Type: application/json");\n$items = [];\nfor ($i = 1; $i <= 40; $i++) { $items[] = ["id" => $i, "hash" => substr(md5("item-$i"), 0, 8)]; }\necho json_encode(["server" => "apache", "sapi" => php_sapi_name(), "count" => count($items)]);\n' > /var/www/site/api/info.php && \
    printf '<!doctype html><html><body><h1>New Pricing Page</h1></body></html>\n' > /var/www/site/new.html && \
    chown -R dev:dev /var/www/site
COPY apache-site.conf /etc/apache2/sites-available/000-default.conf
RUN a2enmod proxy proxy_fcgi proxy_http setenvif headers rewrite >/dev/null && \
    a2dismod mpm_event mpm_worker >/dev/null 2>&1 || true && \
    a2enmod mpm_prefork php8.3 >/dev/null
CMD ["sleep", "infinity"]

FROM base AS nginx
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends \
    nginx php8.3-fpm \
    && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /var/www/site/a/b/c /var/www/site/api && \
    python3 -c 'print("<!doctype html><html><head><title>App</title></head><body><h1>Cloud App</h1>" + "<p>Static content block for web server benchmark testing.</p>\n"*250 + "</body></html>")' > /var/www/site/index.html && \
    cp /var/www/site/index.html /var/www/site/a/b/c/page.html && \
    printf '<?php\nheader("Content-Type: application/json");\n$items = [];\nfor ($i = 1; $i <= 40; $i++) { $items[] = ["id" => $i, "hash" => substr(md5("item-$i"), 0, 8)]; }\necho json_encode(["server" => "nginx", "sapi" => php_sapi_name(), "count" => count($items)]);\n' > /var/www/site/api/info.php && \
    printf '<!doctype html><html><body><h1>New Pricing Page</h1></body></html>\n' > /var/www/site/new.html && \
    chown -R dev:dev /var/www/site
COPY nginx-main.conf /etc/nginx/nginx.conf
COPY nginx-site.conf /etc/nginx/sites-available/default
CMD ["sleep", "infinity"]

FROM base AS bench
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends \
    wrk python3 \
    && rm -rf /var/lib/apt/lists/*
CMD ["sleep", "infinity"]
