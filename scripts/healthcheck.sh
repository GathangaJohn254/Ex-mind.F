#!/bin/bash

# Check if the API is responding
curl -f http://localhost:5000/health || exit 1

# Check database connection
flask db current || exit 1

# Check Redis connection
redis-cli -h redis ping || exit 1

exit 0