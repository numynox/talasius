# The theme is a git submodule. Vesta builds from "git archive", which leaves submodules out,
# so the same commit is fetched here. When you update the submodule, change it here too.
FROM ghcr.io/gohugoio/hugo:v0.153.2@sha256:a6ee7b24769996a0e5bee3bb1e600524fc8112235da854d738b395dfe2099025 AS build
USER root
WORKDIR /src
ADD https://github.com/nunocoracao/blowfish.git#8c401da5f7e07512565ad2ba1a79c56a301699df themes/blowfish
COPY . .
# Placeholders: docker/10-address.sh fills in the address and the links when the container starts.
ENV HUGO_PARAMS_CALLTOACTIONLINKEN=https://link-en.invalid/ \
    HUGO_PARAMS_CALLTOACTIONLINKDE=https://link-de.invalid/ \
    HUGO_PARAMS_CALLTOACTIONLINKIT=https://link-it.invalid/
RUN hugo --baseURL https://site.invalid/__base__/ --destination /out

FROM nginx:1.30-alpine@sha256:83cc137be6094da4a311e2882a048eb15d463ff06250f4c05dd611d27468bdce
COPY docker/nginx.conf.template /etc/nginx/templates/default.conf.template
COPY --chmod=755 docker/10-address.sh /docker-entrypoint.d/10-address.sh
COPY --from=build /out /usr/share/nginx/html
EXPOSE 80
