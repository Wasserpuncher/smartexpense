# SmartExpense API Reference

Complete API documentation for the SmartExpense backend.

## Base URL

```
http://localhost:5000/api
```

## Authentication

SmartExpense uses user IDs for data isolation. After login, store the `user_id` and pass it as a query parameter or in the request body for subsequent requests.

### Storage in Frontend
```javascript
// After login, store user_id
localStorage.setItem('userId', response.user_id);

// Retrieve for API calls
const userId = localStorage.getItem('userId');
```

## Response Format

All responses are JSON with consistent format:

**Success Response:**
```json
{
  "message": "Action successful",
  "data": { /* specific response data */ }
}
```

**Error Response:**
```json
{
  "error": "Description of the error"
}
```

## HTTP Status Codes

- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid input or missing required fields
- `401 Unauthorized` - Invalid credentials
- `404 Not Found` - Resource not found
- `409 Conflict` - Resource already exists (e.g., duplicate email)
- `500 Internal Server Error` - Server error

---

## Authentication Endpoints

### Register User

Create a new user account.

```
POST /auth/register
Content-Type: application/json
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Validation:**
- Email must be valid format (contain @ and .)
- Password must be at least 6 characters
- Email must not already exist

**Response (201):**
```json
{
  "message": "User registered successfully",
  "user_id": 1
}
```

**Error Responses:**
```json
// Invalid email format
{ "error": "Invalid email format" }

// Password too short
{ "error": "Password must be at least 6 characters" }

// Email already exists
{ "error": "Email already registered" }

// Missing fields
{ "error": "Email and password required" }
```

---

### Login

Authenticate user and retrieve user_id.

```
POST /auth/login
Content-Type: application/json
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response (200):**
```json
{
  "message": "Login successful",
  "user_id": 1
}
```

**Error Responses:**
```json
// Invalid credentials
{ "error": "Invalid email or password" }

// Missing fields
{ "error": "Email and password required" }
```

---

## Expense Endpoints

### Get All Expenses

Retrieve all active expenses for the authenticated user.

```
GET /expenses?user_id=1
```

**Query Parameters:**
- `user_id` (required): The user's ID

**Response (200):**
```json
[
  {
    "id": 1,
    "user_id": 1,
    "name": "Netflix",
    "amount": 15.99,
    "category": "Streaming",
    "frequency": "monthly",
    "start_date": "2024-01-01",
    "end_date": null,
    "description": "Netflix Premium subscription",
    "active": 1,
    "created_at": "2024-01-01 10:00:00",
    "updated_at": "2024-01-01 10:00:00"
  },
  {
    "id": 2,
    "user_id": 1,
    "name": "Spotify",
    "amount": 9.99,
    "category": "Music",
    "frequency": "monthly",
    "start_date": "2024-01-15",
    "end_date": null,
    "description": "Family plan",
    "active": 1,
    "created_at": "2024-01-15 12:30:00",
    "updated_at": "2024-01-15 12:30:00"
  }
]
```

**Empty Response (200):**
```json
[]
```

---

### Create Expense

Add a new subscription or expense.

```
POST /expenses
Content-Type: application/json
```

**Request Body:**
```json
{
  "user_id": 1,
  "name": "Netflix",
  "amount": 15.99,
  "category": "Streaming",
  "frequency": "monthly",
  "start_date": "2024-01-01",
  "description": "Netflix Premium"
}
```

**Required Fields:**
- `user_id` - User's ID
- `name` - Subscription/expense name (max 100 chars)
- `amount` - Cost amount (must be > 0)
- `category` - One of: Streaming, Music, Software, Fitness, Food & Dining, Transportation, Shopping, Education, Insurance, Utilities, Other
- `frequency` - One of: daily, weekly, monthly, yearly, once
- `start_date` - Start date (YYYY-MM-DD format)

**Optional Fields:**
- `description` - Additional notes (max 500 chars)
- `end_date` - End date (YYYY-MM-DD format)

**Response (201):**
```json
{
  "message": "Expense created successfully",
  "expense_id": 1
}
```

**Error Responses:**
```json
// Missing required fields
{ "error": "Missing required fields" }

// Invalid frequency
{ "error": "Invalid frequency" }

// Invalid amount
{ "error": "Amount must be greater than 0" }

// Invalid date format
{ "error": "Invalid date format (use YYYY-MM-DD)" }
```

---

### Update Expense

Modify an existing expense.

```
PUT /expenses/1
Content-Type: application/json
```

**Path Parameters:**
- `expense_id` - ID of expense to update

**Request Body:** (all fields optional)
```json
{
  "name": "Netflix Premium Plus",
  "amount": 19.99,
  "category": "Streaming",
  "frequency": "monthly",
  "description": "Updated to higher tier"
}
```

**Response (200):**
```json
{
  "message": "Expense updated successfully"
}
```

**Error Responses:**
```json
// Expense not found
{ "error": "Expense not found" }

// No fields to update
{ "error": "No fields to update" }
```

---

### Delete Expense

Remove an expense (soft delete - marked as inactive).

```
DELETE /expenses/1
```

**Path Parameters:**
- `expense_id` - ID of expense to delete

**Response (200):**
```json
{
  "message": "Expense deleted successfully"
}
```

Note: Deletion is a soft delete. The expense is marked as inactive but not permanently removed from the database.

---

## Analytics Endpoints

### Get Summary

Get comprehensive spending analytics.

```
GET /analytics/summary?user_id=1
```

**Query Parameters:**
- `user_id` (required): The user's ID

**Response (200):**
```json
{
  "monthly_total": 75.98,
  "yearly_total": 911.76,
  "by_category": [
    {
      "category": "Streaming",
      "count": 2,
      "monthly_cost": 28.98
    },
    {
      "category": "Music",
      "count": 1,
      "monthly_cost": 9.99
    },
    {
      "category": "Fitness",
      "count": 1,
      "monthly_cost": 50.00
    }
  ],
  "by_frequency": {
    "monthly": 4,
    "yearly": 1
  }
}
```

**Calculation Details:**

Monthly costs are calculated from all frequencies:
- Daily: `amount × 30`
- Weekly: `amount × 4.33`
- Monthly: `amount × 1`
- Yearly: `amount ÷ 12`
- One-time: `0` (excluded from recurring costs)

Yearly cost = `monthly_total × 12`

---

### Find Duplicates

Identify potential duplicate services in the same category.

```
GET /analytics/duplicates?user_id=1
```

**Query Parameters:**
- `user_id` (required): The user's ID

**Response (200) - With Duplicates:**
```json
{
  "potential_duplicates": [
    {
      "category": "Streaming",
      "ids": "1,2,3",
      "names": "Netflix,Disney+,Hulu",
      "count": 3
    },
    {
      "category": "Music",
      "ids": "4,5",
      "names": "Spotify,Apple Music",
      "count": 2
    }
  ],
  "recommendations": "Review items in same category - you might be paying for duplicate services"
}
```

**Response (200) - No Duplicates:**
```json
{
  "potential_duplicates": [],
  "recommendations": "Review items in same category - you might be paying for duplicate services"
}
```

---

## Categories Endpoint

### Get All Categories

Retrieve available expense categories.

```
GET /categories
```

**Response (200):**
```json
[
  {
    "id": 1,
    "name": "Streaming",
    "icon": "📺"
  },
  {
    "id": 2,
    "name": "Music",
    "icon": "🎵"
  },
  {
    "id": 3,
    "name": "Software",
    "icon": "💻"
  },
  {
    "id": 4,
    "name": "Fitness",
    "icon": "💪"
  },
  {
    "id": 5,
    "name": "Food & Dining",
    "icon": "🍽️"
  },
  {
    "id": 6,
    "name": "Transportation",
    "icon": "🚗"
  },
  {
    "id": 7,
    "name": "Shopping",
    "icon": "🛍️"
  },
  {
    "id": 8,
    "name": "Education",
    "icon": "📚"
  },
  {
    "id": 9,
    "name": "Insurance",
    "icon": "🛡️"
  },
  {
    "id": 10,
    "name": "Utilities",
    "icon": "⚡"
  },
  {
    "id": 11,
    "name": "Other",
    "icon": "📌"
  }
]
```

---

## Health Check Endpoint

### Health Status

Check if the API is running and healthy.

```
GET /health
```

**Response (200):**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00.000000"
}
```

---

## Error Handling

### Common Error Patterns

**Missing Required Parameter:**
```
GET /expenses
# Missing user_id parameter

Response (400):
{ "error": "user_id required" }
```

**Invalid JSON:**
```
POST /expenses
Content-Type: application/json
Body: {invalid json

Response (400):
{ "error": "Invalid JSON" }
```

**Database Error:**
```
Response (500):
{ "error": "Internal server error" }
```

---

## Rate Limiting

Currently, there is no rate limiting implemented. For production:
- Implement request rate limiting
- Add API key authentication
- Monitor usage patterns

---

## CORS Headers

The API includes CORS headers for cross-origin requests:
```
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: Content-Type
```

---

## Request Examples

### Using cURL

**Register:**
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

**Create Expense:**
```bash
curl -X POST http://localhost:5000/api/expenses \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "name": "Netflix",
    "amount": 15.99,
    "category": "Streaming",
    "frequency": "monthly",
    "start_date": "2024-01-01"
  }'
```

**Get Analytics:**
```bash
curl http://localhost:5000/api/analytics/summary?user_id=1
```

---

### Using JavaScript Fetch

```javascript
// Register
const registerResponse = await fetch('http://localhost:5000/api/auth/register', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'user@example.com',
    password: 'password123'
  })
});
const userData = await registerResponse.json();

// Get Expenses
const expensesResponse = await fetch(
  `http://localhost:5000/api/expenses?user_id=${userData.user_id}`
);
const expenses = await expensesResponse.json();

// Create Expense
const createResponse = await fetch('http://localhost:5000/api/expenses', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    user_id: userData.user_id,
    name: 'Netflix',
    amount: 15.99,
    category: 'Streaming',
    frequency: 'monthly',
    start_date: '2024-01-01'
  })
});
```

---

## API Best Practices

1. **Always check response status**: Not all errors return 200
2. **Store user_id safely**: Use localStorage or session storage
3. **Validate input before sending**: Prevent unnecessary errors
4. **Handle CORS errors**: Ensure backend is running
5. **Use meaningful error messages**: Log error details for debugging
6. **Don't expose API in frontend**: Backend should handle auth

---

## Versioning

Current API Version: **v1**

Future versions will be available at `/api/v2/`, `/api/v3/`, etc.

---

## Support

For API issues or questions:
1. Check this documentation
2. Review test cases in `tests/test_backend.py`
3. Check browser developer console for error details
4. Verify backend is running on correct port

---

Last Updated: December 2024
