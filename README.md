# URL Shortener API

A simple REST API built with **Python and FastAPI** that converts long URLs into short links. It also tracks the number of clicks for each shortened URL.

## Features

- Create short URLs from valid HTTP/HTTPS links.
- Generate unique 6-character codes.
- Redirect users to the original URL.
- Track the number of clicks.
- View URL statistics.
- Validate submitted URLs.
- Store data using SQLite.
- Handle errors with clear JSON responses.

## Technologies Used

- **Python** – Programming language
- **FastAPI** – REST API framework
- **Uvicorn** – ASGI server
- **SQLAlchemy** – Database management
- **SQLite** – Database
- **Pydantic** – Data validation
- **Pytest** – Automated testing

## Installation

1. Clone the repository:

```bash
git clone https://github.com/Wissalsoltane/url_shorten
cd url-shortener
```

2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

Start the server:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

- **API:** http://127.0.0.1:8000
- **Swagger Documentation:** http://127.0.0.1:8000/docs

## API Endpoints

### 1. Create a Short URL

**POST** `/api/shorten`

Request:

```json
{
  "url": "https://www.google.com"
}
```

Response:

```json
{
  "original_url": "https://www.google.com",
  "short_code": "Ab12Xy",
  "short_url": "http://localhost:8000/Ab12Xy",
  "clicks": 0
}
```

### 2. Redirect to Original URL

**GET** `/{code}`

Redirects users to the original URL and increments the click counter.

### 3. Get URL Statistics

**GET** `/{code}/stats`

Returns information about a shortened URL, including:

- Original URL
- Short code
- Number of clicks
- Creation date

## Testing

To test the API:

1. Start the application.
2. Open http://127.0.0.1:8000/docs.
3. Use Swagger UI to test the available endpoints.
4. Create a short URL and test its redirection.
5. Check the statistics endpoint.


## Security and Validation

- Only HTTP and HTTPS URLs are accepted.
- Short codes are generated using Python's `secrets` module.
- Duplicate short codes are prevented using database constraints.
- Invalid URLs and unknown codes return appropriate error responses.
- The API does not visit or fetch submitted URLs.

## Future Improvements

- Add user authentication.
- Add custom short URLs.
- Add link expiration.
- Implement rate limiting.
- Support PostgreSQL.

---

