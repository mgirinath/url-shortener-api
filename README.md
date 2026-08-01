# url-shortener-api

A minimal REST API for shortening URLs, built with Flask and SQLite. No external services required.

## Features
- Shorten any valid URL into a 6-character code
- Redirects short codes to the original URL
- Tracks click counts per short URL
- Simple SQLite storage — zero setup

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/url-shortener-api.git
cd url-shortener-api
pip install -r requirements.txt
```

## Running the server

```bash
python app.py
```

The API will be available at `http://localhost:5000`.

## API Reference

### Shorten a URL
```
POST /shorten
Content-Type: application/json

{ "url": "https://example.com/some/very/long/link" }
```
**Response (201):**
```json
{ "code": "aZ3kD9", "short_url": "/aZ3kD9" }
```

### Follow a short URL
```
GET /<code>
```
Redirects (302) to the original URL and increments its click count.

### Get stats for a short URL
```
GET /stats/<code>
```
**Response:**
```json
{ "code": "aZ3kD9", "original_url": "https://example.com/...", "clicks": 4 }
```

### Health check
```
GET /health
```

## Example with curl

```bash
curl -X POST http://localhost:5000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://anthropic.com"}'
```

## Roadmap
- [ ] Custom short codes
- [ ] Expiring links
- [ ] Rate limiting

## License
MIT
