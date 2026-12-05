docker build -t student-app:local .
docker run --rm -p 18080:8080 student-app:local
curl http://127.0.0.1:18080/health
curl "http://127.0.0.1:18080/add?a=2&b=3"
