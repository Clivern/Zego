Feature: Public routes

  Health, readiness and metrics need no sign-in.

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
