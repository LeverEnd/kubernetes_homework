FROM python

ENV APP_MODE=server
ENV VERSION=2.0
WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt
COPY app.py ./

CMD ["python", "app.py"]

EXPOSE 5000