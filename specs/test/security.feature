Feature: Security headers and errors

  Every HTTP response carries the security headers, and unknown API routes
  answer with the same JSON error shape.

  Background:
    Given the server is running

  @smoke
  Scenario: API responses carry the security headers
    When the user GETs /api/v1/options
    Then the response is 200
    And the header x-content-type-options is "nosniff"
    And the header x-frame-options is "DENY"
    And the header referrer-policy is "strict-origin-when-cross-origin"

  Scenario: Unknown API routes answer with a JSON 404
    When the user GETs /api/v1/missing
    Then the response is 404
    And the header content-type is "application/json"
    And the body is {"errorMessage": "Not Found"}
