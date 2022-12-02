Feature: Frontend

  The built Vue app is served from the same server. Every page is the same
  blank page with the options table. It needs `make web-build` to have run.

  Background:
    Given the server is running with a built frontend

  @smoke
  Scenario: The root serves the app shell
    When the user GETs /
    Then the response is 200
    And the header content-type is "text/html; charset=utf-8"
    And the body contains "<div id=\"app\">"

  Scenario: Client routes fall back to the app shell
    When the user GETs /some/deep/page
    Then the response is 200
    And the body contains "<div id=\"app\">"

  Scenario: Built assets are served with their content type
    Given the user GETs /
    When the user GETs the first /assets/ file named in the page
    Then the response is 200
    And the header content-type is "text/css; charset=utf-8" or "text/javascript; charset=utf-8"

  Scenario: Paths outside the build folder are not served
    When the user GETs /..%2Fpyproject.toml
    Then the response is 200
    And the body does not contain "[project]"
