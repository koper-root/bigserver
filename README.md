# bigserver
It's django based web for different server. Server listen 8000 port

To build docker run

docker build -t bigserver-radio-1 -f Dockerfile .

To run web srv

docker run -p8000:8000 -d --name bigserver-radio-1 -t bigserver-radio-1
