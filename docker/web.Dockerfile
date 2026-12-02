FROM nginx:1.30.8-alpine
COPY web/nginx.conf /etc/nginx/conf.d/default.conf
COPY web/proxy_headers.inc /etc/nginx/conf.d/proxy_headers.inc
COPY web/public /usr/share/nginx/html
COPY web/placeholder/index.html /usr/share/nginx/html/index.html
