FROM python:3.11-slim

ARG USER_ID
ARG GROUP_ID

ENV USER_NAME=benachmark_user
ENV GROUP_NAME=benachmark_gruppe
ENV USER_ID=${USER_ID:-1000}
ENV GROUP_ID=${GROUP_ID:-1000}

RUN apt-get update && \
    apt-get install -y php-cli git curl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN addgroup --gid ${GROUP_ID} ${GROUP_NAME}
RUN adduser --disabled-password --gecos '' --uid ${USER_ID} --ingroup ${GROUP_NAME} ${USER_NAME}

RUN echo "USER: ${USER_ID} - GROUP: ${GROUP_ID}"

RUN chown -R ${USER_NAME}:${GROUP_NAME} /app 

COPY . .

RUN chown -R ${USER_ID}:${GROUP_NAME} /app

USER ${USER_NAME}

RUN pip install --no-cache-dir -r requirements.txt
