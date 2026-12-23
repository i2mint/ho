> built 2026-12-23 15:40 UTC from 41488ea (master) · ho 0.0.18. Details: build_info.json

# index.html.md

# ho

Http Objects - Tools to make python interfaces to http services.

Technically speaking, this is lightweight Python library for turning URL templates and OpenAPI specifications into usable Python functions.

Informally speaking, this package gives you tools to make task-specific python objects that talk to the internet.

To install:	`pip install ho`

## Quick Start

The most common scenario: You have a URL template with placeholders and want to quickly create a Python function to make API calls:

```python
from ho import route_to_func

# Create a function from a URL template
search_google = route_to_func("https://www.google.com/search?q={search_term}")

# Use the function as if it were hand-written
results = search_google("python openapi")
results[:40] + '...' + results[-20:]
```

```none
'<!doctype html><html itemscope="" itemty...      </body></html>'
```

That’s it! The library handles parameter extraction, HTTP requests, and response processing automatically.

Well. Not really “that’s it”. Of course, there’s many more control parameters to extend this further. Let’s have a look at a few.

## How It Works

This is what happened under the hood, when you do just a `func = route_to_func(url_template)`.

1. Parses your URL template
2. Generates an [OpenAPI Specification](https://www.openapis.org/) (formerly known as Swagger)
3. Creates a Python function with the correct signature based on this specification
4. Sets up all the necessary HTTP request handling

Of course, there’s a much more direct route from a url template to a function.
You can specify pretty much any aspect of a webservice API, using the OpenAPI Specification.
We chose to go via the OpenAPI specification because it enables us to quickly connect to a
[huge ecosystem of other tools](https://openapi.tools/) you’ll then be able to use.

The [OpenAPI Specification](https://swagger.io/specification/) is an [industry standard](https://theirstack.com/en/technology/openapi-specification) for describing HTTP APIs in a language-agnostic way.
Today, most significant APIs publish such specifications, enabling automatic
[code generation](https://openapi-generator.tech/docs/generators/) in various programming languages.

While traditional approaches often use static code generation, this library provides a dynamic runtime solution to create Python interfaces to HTTP services using OpenAPI specifications.

Now, it’s not always what you want. Once your API is stable, static code is usually a better idea. But in many cases, you don’t want to have to generate static code, put it in your python path, import it, and all that jazz.

This is when `ho` is the tool you want.

## More Examples

### Path Parameters with Default Values

```python
# URL with path and query parameters including defaults
get_country = route_to_func(
    "https://restcountries.com/v3.1/name/{country_name}?fullText={full_text:false}",
    description="Get country information by name",
    param_types={"country_name": "string", "full_text": "boolean"}
)

# Call with required parameters, using defaults for the rest
countries = get_country(country_name="germany")

# Or override the defaults
exact_match = get_country(country_name="germany", full_text=True)
```

### Custom Headers and Authentication

This is to demo cases where the API needs authentication.

The example will work only if you have a GitHub token that you placed in an environmental variable called `GITHUB_TOKEN`.

(If you don’t have one, go get one, it’s free! We like free!)

```python
# API requiring authentication
import os 

github_api = route_to_func(
    "https://api.github.com/repos/{owner}/{repo}/issues",
    description="List issues for a repository",
    custom_headers={
        "Authorization": os.environ.get("GITHUB_TOKEN"),
        "Accept": "application/vnd.github.v3+json"
    }
)
```

Let’s play with that:

```python
issues = github_api(owner="openai", repo="openai-python")

first_issue = issues[0] if issues else None
if first_issue:
    print(f"Issue fields: {list(first_issue)}")
    print(f"First issue title: {issues[0]['title']}")

```

```none
Issue fields: ['url', 'repository_url', 'labels_url', 'comments_url', 'events_url', 'html_url', 'id', 'node_id', 'number', 'title', 'user', 'labels', 'state', 'locked', 'assignee', 'assignees', 'milestone', 'comments', 'created_at', 'updated_at', 'closed_at', 'author_association', 'type', 'active_lock_reason', 'draft', 'pull_request', 'body', 'closed_by', 'reactions', 'timeline_url', 'performed_via_github_app', 'state_reason']
First issue title: feat(api): return better error message on missing embedding
```

# More (non runnable) examples

The rest of these examples are not runnable, but just illustrative of the functionalities of `ho`.

## POST Requests with JSON Body

```python
# Creating resources with POST
create_item = route_to_func(
    "https://api.example.com/items",
    method="post",
    description="Create a new item",
    param_types={"name": "string", "price": "number"}
)

new_item = create_item(name="New Product", price=19.99)
```

## Working with Full OpenAPI Specifications

If you have an existing OpenAPI specification file:

```python
import yaml
from ho import routes_to_funcs

# Load the OpenAPI spec
with open('api_spec.yaml', 'r') as f:
    spec = yaml.safe_load(f)

# Create functions for all endpoints
api_client = routes_to_funcs(spec, "https://api.example.com")

# Use the functions
users = api_client['get', '/users']()
user = api_client['get', '/users/{id}'](id=123)
```

Or convert them to a namespace for even easier access:

```python
from ho import routes_to_namespace

# Create a namespace with all API functions
api = routes_to_namespace(spec, "https://api.example.com")

# Access functions by their generated names
users = api.get_users()
user = api.get_users_id_(id=123)
```

## Advanced Features

### Custom Response Processing

```python
def process_xml_response(response):
    import xml.etree.ElementTree as ET
    root = ET.fromstring(response.text)
    # Process the XML
    return {"processed": True, "data": root}

xml_api = route_to_func(
    "https://api.example.com/xml/{resource}",
    egress=process_xml_response
)
```

### Error Handling

```python
def custom_error_handler(response, exception=None):
    if exception:
        print(f"Request failed: {exception}")
        return {"error": str(exception)}
    
    if response.status_code >= 400:
        print(f"API error: {response.status_code}")
        return {"error": response.text}
    
    return response

api = route_to_func(
    "https://api.example.com/{resource}",
    error_handler=custom_error_handler
)
```

## Why Use This Library?

1. **No Code Generation**: Unlike traditional OpenAPI tools that generate static code, this library creates functions dynamically at runtime.
2. **Simplified Interface**: Turn complex HTTP API calls into simple Python function calls.
3. **Type Hints and Documentation**: Generated functions include proper signatures and docstrings.
4. **Flexibility**: Works with both simple URL templates and complete OpenAPI specifications.
5. **Lightweight**: No complex dependencies or build processes required.

## Comparison to Other Tools

Most OpenAPI tools like [OpenAPI Generator](https://openapi-generator.tech/) generate static code in multiple languages. This approach requires a build step and often results in large codebases. Our library provides a lightweight alternative with dynamic function creation at runtime, which is perfect for Python’s dynamic nature and for rapid prototyping.

## Installation

```bash
pip install ho
```

## License

MIT


# api.html.md

# API reference

| [`ho`](_autosummary/ho.html.md#module-ho)   | Tools to make python interface objects for http services   |
|-----------------------------------------------------------------|------------------------------------------------------------|


# _autosummary/ho.html.md

# ho

Tools to make python interface objects for http services

### Modules

| [`base`](_autosummary/ho.base.html.md#module-ho.base)   | HO base objects   |
|------------------------------------------------------------------------|-------------------|
| [`util`](_autosummary/ho.util.html.md#module-ho.util)   | Utils for HO      |


# _autosummary/ho.base.html.md

# ho.base

HO base objects

### Module Attributes

| [`PYTHON_NAME_KEY`](_autosummary/ho.base.html.md#ho.base.PYTHON_NAME_KEY)   | A parameter schema's `x-python-name` is the name of the Python argument to send under the parameter's own (spec) name, e.g. the placeholder `search_term` of `?q={search_term}`.                                                |
|--------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| [`COMPOSED_INTO_KEY`](_autosummary/ho.base.html.md#ho.base.COMPOSED_INTO_KEY) | A query parameter's schema says `x-ho-composed-into: <key>` when it is one placeholder of a query value that has more in it (`?r={lo}-{hi}`); the operation's `x-ho-query-templates` holds that value's template (`{lo}-{hi}`). |
| [`STATIC_QUERY_KEY`](_autosummary/ho.base.html.md#ho.base.STATIC_QUERY_KEY)  | The operation's constant query parameters (`?lang=en`), sent on every request.                                                                                                                                                  |

### Functions

| [`default_error_handler`](_autosummary/ho.base.html.md#ho.base.default_error_handler)(response[, exception])      | Default error handling: raise for status and return exception info if any              |
|----------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| [`default_response_processor`](_autosummary/ho.base.html.md#ho.base.default_response_processor)(response)              | Try to return response as JSON, fallback to text and then content                      |
| [`default_route_maker`](_autosummary/ho.base.html.md#ho.base.default_route_maker)(route_spec[, method, ...])    | Convert various input formats to a ju.oas.Route object, optionally modifying the spec. |
| [`minimal_openapi_template`](_autosummary/ho.base.html.md#ho.base.minimal_openapi_template)(api_path[, method, ...]) | Create a minimal OpenAPI template with just the essential elements.                    |
| [`route_to_func`](_autosummary/ho.base.html.md#ho.base.route_to_func)(route[, base_url, ...])             | Generate a Python function from an OpenAPI route specification.                        |
| [`routes_to_funcs`](_autosummary/ho.base.html.md#ho.base.routes_to_funcs)(spec_or_routes, base_url, \*)     | Convert all routes in an OpenAPI specification to Python functions.                    |
| `routes_to_namespace`(spec_or_routes, ...)                                                         |                                                                                        |
| [`update_spec`](_autosummary/ho.base.html.md#ho.base.update_spec)(spec, path, method[, ...])            | Update an OpenAPI spec with provided parameters for a specific path and method.        |
| [`url_template_to_func`](_autosummary/ho.base.html.md#ho.base.url_template_to_func)(url_template, \*[, ...])     | Convert a URL template directly to a Python function.                                  |
| [`url_template_to_openapi`](_autosummary/ho.base.html.md#ho.base.url_template_to_openapi)(url_template, \*[, ...])  | Convert a URL template with placeholders to an OpenAPI specification.                  |

### ho.base.COMPOSED_INTO_KEY *= 'x-ho-composed-into'*

A query parameter’s schema says `x-ho-composed-into: <key>` when it is one
placeholder of a query value that has more in it (`?r={lo}-{hi}`); the
operation’s `x-ho-query-templates` holds that value’s template (`{lo}-{hi}`).

### ho.base.PYTHON_NAME_KEY *= 'x-python-name'*

A parameter schema’s `x-python-name` is the name of the Python argument to
send under the parameter’s own (spec) name, e.g. the placeholder `search_term`
of `?q={search_term}`.

### ho.base.STATIC_QUERY_KEY *= 'x-ho-static-query'*

The operation’s constant query parameters (`?lang=en`), sent on every request.

### ho.base.default_error_handler(response, exception=None)

Default error handling: raise for status and return exception info if any

### ho.base.default_response_processor(response)

Try to return response as JSON, fallback to text and then content

### ho.base.default_route_maker(route_spec, method='get', description='', param_types=None, param_descriptions=None, param_defaults=None, response_schema=None, openapi_template=None)

Convert various input formats to a ju.oas.Route object, optionally modifying the spec.

### Parameters

> - ju.oas.Route: returned unchanged
> - str: treated as a URL template and converted to a Route
> - dict: treated as an OpenAPI spec and converted to a Route
> - tuple: (method, endpoint) or (method, endpoint, spec)

method
```rst
str, optional
```

: HTTP method to use when route_spec is a string (default: “get”)

description
```rst
str, optional
```

: Description to override or set for the endpoint

param_types
```rst
dict, optional
```

: Dictionary mapping parameter names to their types

param_descriptions
```rst
dict, optional
```

: Dictionary mapping parameter names to their descriptions

param_defaults
```rst
dict, optional
```

: Dictionary mapping parameter names to their default values

response_schema
```rst
dict, optional
```

: Schema for the response

openapi_template
```rst
dict, optional
```

: Custom OpenAPI template for string inputs

### Returns

### ho.base.minimal_openapi_template(api_path, method='get', description='')

Create a minimal OpenAPI template with just the essential elements.

### ho.base.route_to_func(route, base_url=None, `*`, route_maker=None, method='get', session=None, error_handler=None, timeout=30, egress=None, custom_headers=None, name=None, description='', param_types=None, param_descriptions=None, param_defaults=None, response_schema=None, openapi_template=None)

Generate a Python function from an OpenAPI route specification.

The generated function will make HTTP requests to the web service
according to the route’s method and parameters.

### Parameters

> - ju.oas.Route: An OpenAPI route specification
> - str: A URL template with placeholders (e.g., “[https://api.example.com/items](https://api.example.com/items)/{id}”)
> - dict: An OpenAPI specification dictionary
> - tuple: (method, endpoint) or (method, endpoint, spec)

base_url
```rst
str, optional
```

: The base URL of the web service. If None, attempts to extract from the OpenAPI spec’s
  servers array. At least one of base_url or a server URL in the spec must be provided.

route_maker
```rst
callable, optional
```

: A function to convert the route parameter to a ju.oas.Route object.
  If None, default_route_maker is used.

method
```rst
str, optional
```

: HTTP method to use when route is a string template (default: “get”)

session
```rst
requests.Session, optional
```

: A session object to use for requests. If None, a new session will be created for each request.

error_handler
```rst
callable, optional
```

: A function to handle request errors. Should accept (response, exception) and return a value or raise.
  Called with each response: returning that same response object (or None) goes
  on to `egress`, and any other value is returned as the call’s result.

timeout
```rst
int, optional
```

: Request timeout in seconds.

egress
```rst
callable, optional
```

: A function to process the response before returning. If None, JSON will be attempted first,
  then text, then binary content.

custom_headers
```rst
dict, optional
```

: Custom headers to include in all requests.

name
```rst
str, optional
```

: The name of the generated function. If None, a default name will be generated based on the route.

### Returns

### Example

---
```pycon
>>> # Using a Route object
>>> from ju.oas import Routes
>>> routes = Routes(openapi_spec)
>>> get_items = route_to_func(routes['get', '/items'], 'https://api.example.com')
```

```pycon
>>> # Using a URL template
>>> get_item = route_to_func("https://api.example.com/items/{item_id}", 'https://api.example.com')
>>> item = get_item(item_id="abc123")
```

```pycon
>>> # Using an OpenAPI spec dictionary
>>> spec = {"openapi": "3.0.3", "paths": {"/items": {"get": {"parameters": [...]}}}}
>>> get_items = route_to_func(spec, 'https://api.example.com')
```

### ho.base.routes_to_funcs(spec_or_routes, base_url, `*`, name_as_key=False, \*\*route_to_func_kwargs)

Convert all routes in an OpenAPI specification to Python functions.

### Parameters

base_url
```rst
str
```

: The base URL of the web service.

name_as_key
```rst
bool, optional
```

: If True, use the function name as the key in the returned dictionary.
  If False, use a tuple of (method, endpoint) as the key.

\*\*route_to_func_kwargs :
: Additional keyword arguments to pass to route_to_func.

### Returns

### Example

---
```pycon
>>> from ju.oas import Routes
>>> routes = Routes(openapi_spec)
>>> api_functions = routes_to_funcs(routes, 'https://api.example.com')
>>> items = api_functions['get', '/items'](type='electronics')
```

### ho.base.update_spec(spec, path, method, description=None, param_types=None, param_descriptions=None, param_defaults=None, response_schema=None)

Update an OpenAPI spec with provided parameters for a specific path and method.

### Parameters

path
```rst
str
```

: The endpoint path.

method
```rst
str
```

: The HTTP method.

description
```rst
str, optional
```

: New description to set.

param_types
```rst
dict, optional
```

: Parameter types to update.

param_descriptions
```rst
dict, optional
```

: Parameter descriptions to update.

param_defaults
```rst
dict, optional
```

: Parameter defaults to update.

response_schema
```rst
dict, optional
```

: Response schema to update.

### Returns

### ho.base.url_template_to_func(url_template, `*`, method='get', description='', param_types=None, param_descriptions=None, param_defaults=None, response_schema=None, openapi_template=None, session=None, error_handler=None, timeout=30, egress=None, custom_headers=None)

Convert a URL template directly to a Python function.

### Parameters

> - Simple: {param_name}
> - With default: {param_name:default_value}
>   Examples:
> - “[https://example.com/mall](https://example.com/mall)/{store}/{item_id:1}”
> - “[https://www.google.com/search](https://www.google.com/search)?q={search_term}”

method
```rst
str, optional
```

: HTTP method for the endpoint (default: “get”)

description
```rst
str, optional
```

: Description of the endpoint

param_types
```rst
dict, optional
```

: Dictionary mapping parameter names to their types (string, integer, etc.)

param_descriptions
```rst
dict, optional
```

: Dictionary mapping parameter names to their descriptions

param_defaults
```rst
dict, optional
```

: Dictionary mapping parameter names to their default values

response_schema
```rst
dict, optional
```

: Schema for the response

openapi_template
```rst
dict, optional
```

: Custom OpenAPI template instead of using the minimal default

session
```rst
requests.Session, optional
```

: A session object to use for requests

error_handler
```rst
callable, optional
```

: A function to handle request errors, taking (response, exception=None).
  Returning that same response object (or None) goes on to `egress`, and any
  other value is returned as the call’s result.

timeout
```rst
int, optional
```

: Request timeout in seconds

egress
```rst
callable, optional
```

: A function to process the response before returning

custom_headers
```rst
dict, optional
```

: Custom headers to include in all requests

### Returns

### Example

---
```pycon
>>> from types import SimpleNamespace
>>> sent = []
>>> def fake_get(**kwargs):  # stands in for a real session, so no network
...     sent.append(kwargs)
...     return SimpleNamespace(text="<html>", raise_for_status=lambda: None)
>>> search_google = url_template_to_func(
...     "https://www.google.com/search?q={search_term}",
...     description="Search Google",
...     egress=lambda response: response.text,
...     session=SimpleNamespace(get=fake_get),
... )
>>> search_google(search_term="Python")
'<html>'
>>> sent[0]["url"]
'https://www.google.com/search'
>>> sent[0]["params"]  # sent under the template's key, not the argument's name
{'q': 'Python'}
```

```pycon
>>> # Example using REST Countries API with path and query parameters
>>> get_country = url_template_to_func(
...     "https://restcountries.com/v3.1/name/{country_name}?fullText={full_text:false}&fields={fields:name,capital,population}",
...     description="Get country information by name",
...     param_types={"country_name": "string", "full_text": "boolean", "fields": "string"},
...     param_descriptions={
...         "country_name": "Name of the country to search for",
...         "full_text": "Whether to match the full text of the name (true) or partial match (false)",
...         "fields": "Comma-separated list of fields to include in the response"
...     }
... )
>>> import inspect
>>> print(inspect.signature(get_country))  # View the generated function signature
(country_name: str, full_text: bool = 'false', fields: str = 'name,capital,population')
```

```pycon
>>> # Example using TheMealDB API with multiple query parameters
>>> search_meals = url_template_to_func(
...     "https://www.themealdb.com/api/json/v1/1/filter.php?c={category:Dessert}&a={area:}",
...     description="Search for meals by category and area",
...     param_types={"category": "string", "area": "string"},
...     param_descriptions={
...         "category": "The category of meals to search for (e.g., Seafood, Dessert)",
...         "area": "The area/country of origin (optional, e.g., Italian, American)"
...     }
... )
>>> # search_meals can be called with either or both parameters:
>>> # italian_desserts = search_meals(area="Italian")  # Uses default category="Dessert"
>>> # seafood_meals = search_meals(category="Seafood")  # No area specified
```

### ho.base.url_template_to_openapi(url_template, `*`, method='get', description='', param_types=None, param_descriptions=None, param_defaults=None, response_schema=None, openapi_template=None)

Convert a URL template with placeholders to an OpenAPI specification.

### Parameters

> - Simple: {param_name}
> - With default: {param_name:default_value}

method
```rst
str, optional
```

: HTTP method for the endpoint (default: “get”)

description
```rst
str, optional
```

: Description of the endpoint

param_types
```rst
dict, optional
```

: Dictionary mapping parameter names to their types

param_descriptions
```rst
dict, optional
```

: Dictionary mapping parameter names to their descriptions

param_defaults
```rst
dict, optional
```

: Dictionary mapping parameter names to their default values

response_schema
```rst
dict, optional
```

: Schema for the response

openapi_template
```rst
dict, optional
```

: Custom OpenAPI template to use instead of the default minimal one

### Returns


# _autosummary/ho.util.html.md

# ho.util

Utils for HO

### Functions

| [`extract_placeholders`](_autosummary/ho.util.html.md#ho.util.extract_placeholders)(url_template)   | Extract all placeholders from a URL template, including their inline defaults.   |
|---------------------------------------------------------------------------------------|----------------------------------------------------------------------------------|

### Classes

| [`SimpleMappingNamespace`](_autosummary/ho.util.html.md#ho.util.SimpleMappingNamespace)   | A simple mapping namespace that allows attribute access and dictionary-like access.   |
|---------------------------------------------------------------------------|---------------------------------------------------------------------------------------|

### *class* ho.util.SimpleMappingNamespace

Bases: [`SimpleNamespace`](https://docs.python.org/3/library/types.html#types.SimpleNamespace), [`Mapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)

A simple mapping namespace that allows attribute access and dictionary-like access.

```pycon
>>> s = SimpleMappingNamespace(a=1, b=2)
>>> list(s)
['a', 'b']
>>> s.a
1
>>> s['b']
2
```

### ho.util.extract_placeholders(url_template)

Extract all placeholders from a URL template, including their inline defaults.

### Parameters

### Returns

### Example

---
```pycon
>>> extract_placeholders("https://example.com/{category:books}/items?page={page:1}&limit={limit:10}")
{'category': 'books', 'page': '1', 'limit': '10'}
```


# ai-agents.html.md

# For AI agents

`ho` ships artifacts for coding agents alongside its code. This page lists
them, says where each lives in the repository, and points at the
machine-readable copies of this documentation.

## Instruction files

Files agents read before working in this repository.

- [`CLAUDE.md`](https://github.com/i2mint/ho/tree/HEAD/CLAUDE.md): read by Claude Code

## Machine-readable documentation

This site publishes the same documentation in forms that fit an agent’s context window:

- [`llms.txt`](https://i2mint.github.io/ho/llms.txt): an index of every page with a one-line description ([llms.txt](https://llmstxt.org) format)
- [`ho.md`](https://i2mint.github.io/ho/ho.md): the whole documentation as one Markdown file
- `<page>.html.md`: a rendered Markdown twin of every page, advertised from each page’s `<head>` with `<link rel="alternate" type="text/markdown">`
- [`objects.inv`](https://i2mint.github.io/ho/objects.inv): the Sphinx inventory: a symbol-to-URL index (`sphobjinv convert plain objects.inv -`)


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-23 15:40 UTC** from commit 41488ea on branch master, for **ho 0.0.18** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.18) is behind the latest release on PyPI (0.0.19): `pip install ho` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 41488ea0b1e0ddb4a20f3a4c71aab25b61c9924a |
| Branch              | master                                   |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/ho             |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/ho                                                                     |
| Run          | 51371414884                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | 41488ea0b1e0ddb4a20f3a4c71aab25b61c9924a (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.28  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                             |
|---------------|-----------------------------|
| theme         | auto (Sphinx theme shibuya) |
| accent        | #555f00                     |
| api_generator | autosummary                 |
| ignore        | tests/, scrap/, examples/   |
| agent_outputs | true                        |
| aggregates    | md                          |
| ai_artifacts  | true                        |

## Package on PyPI

Latest release: 0.0.19, newer than the documented version (0.0.18).

## Reproduce

```bash
git clone https://github.com/i2mint/ho && cd ho
git checkout 41488ea0b1e0ddb4a20f3a4c71aab25b61c9924a
pip install "epythet==0.2.28"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


