Feature: Options

  GET /api/v1/options returns the rows of the options table, sorted by key.
  The first migration seeds five rows: app.name, app.version, feature.database,
  feature.workers and log.level.

  Background:
    Given the server is running

  @smoke
  Scenario: Listing returns the seeded options
    When the user GETs /api/v1/options
    Then the response is 200
    And the body is a list with 5 items
    And the body contains {"key": "app.name", "value": "Zego"}

  Scenario: Options are sorted by key
    When the user GETs /api/v1/options
    Then the response is 200
    And the keys in the body are sorted ascending

  Scenario: Each option has a key and a value
    When the user GETs /api/v1/options
    Then the response is 200
    And every item has a "key" and a "value"

  Scenario: A trailing slash is not a route
    When the user GETs /api/v1/options/
    Then the response is 404
    And the body is {"errorMessage": "Not Found"}
