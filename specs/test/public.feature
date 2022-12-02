Feature: Public routes

  Health, readiness, metrics and the OpenAPI schema need no sign-in.

  Background:
    Given the server is running

  @smoke
  Scenario: Health reports that the process is running
    When the user GETs /_health
    Then the response is 200
    And the body is {"status": "ok"}

  @smoke
  Scenario: Readiness reports that the database answers
    When the user GETs /_ready
    Then the response is 200
    And the body is {"status": "ok"}

  Scenario: Metrics are served as Prometheus text
    Given the user GETs /_health
    When the user GETs /_metrics
    Then the response is 200
    And the body contains "http_requests_total"
    And the body contains "/_health"

  Scenario: The OpenAPI schema lists the API routes
    When the user GETs /openapi.json
    Then the response is 200
    And the body has paths
    And the body contains "/api/v1/options"
    And the body contains "\"title\":\"ZEGO\""

  Scenario: The OpenAPI schema omits metrics
    When the user GETs /openapi.json
    Then the response is 200
    And the body does not contain "/_metrics"

  Scenario: The interactive docs are served
    When the user GETs /docs
    Then the response is 200
    And the header content-type is "text/html; charset=utf-8"
