Write-Host "Starting Docker infrastructure..."
docker-compose up -d

Write-Host "Waiting 15 seconds for LocalStack to initialize..."
Start-Sleep -Seconds 15

Write-Host "Populating LocalStack SQS Queue..."
# Using the Dockerized Go command we got working earlier!
$env:AWS_ACCESS_KEY_ID="test"
$env:AWS_SECRET_ACCESS_KEY="test"
docker run --rm -e AWS_ACCESS_KEY_ID=test -e AWS_SECRET_ACCESS_KEY=test -v ${PWD}:/app -w /app golang:1.20 bash -c "go mod tidy && go run message_generator.go"

Write-Host "Setting up Python environment..."
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

Write-Host "Starting the ETL pipeline..."
python src\main.py

Write-Host "Pipeline execution complete!"