"""
Reusable fixture data for API tests.
"""

# Sample user payload
SAMPLE_USER_DATA = {
    "name": "Test User",
    "email": "testuser@example.com",
    "username": "testuser",
    "website": "https://example.com",
    "phone": "9999999999",
    "address": {
        "street": "Test Street",
        "suite": "Suite 101",
        "city": "Test City",
        "zipcode": "000000",
        "geo": {
            "lat": "0.0000",
            "lng": "0.0000",
        },
    },
    "company": {
        "name": "Test Company",
        "catchPhrase": "API Automation",
        "bs": "test automation",
    },
}

# Invalid user payload
INVALID_USER_DATA = {
    "name": "",
    "email": "invalid-email",
    "username": None,
    "phone": "123",
}

# Sample post payload
SAMPLE_POST_DATA = {
    "title": "Sample API Test Post",
    "body": "This payload is used for API automation testing.",
    "userId": 1,
}