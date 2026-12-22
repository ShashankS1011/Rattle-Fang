# Middleware order in route groups

Fang executes middleware sequentially from outer global handlers down to nested group and route-specific callbacks. This guide references [tests/consumer/group_example.rt](../tests/consumer/group_example.rt) as its executable baseline.

## Middleware hierarchy

When building a router, middleware callbacks can be attached at four distinct levels:

1. **Global middleware**: Configured during `RouterBuilder::new(&[global_middleware])`. Runs on all requests registered with the router.
2. **Outer group middleware**: Defined on a `RouteGroup::new(b"/prefix", &[outer_middleware])`. Runs for all routes under that prefix.
3. **Nested group middleware**: Attached via `group.nested(b"/subpath", &[nested_middleware])`. Runs for routes inside the sub-group after outer group middleware.
4. **Route-level middleware**: Passed directly to `builder.add_group_pattern(&group, b"GET", b"/pattern", handler, &[route_middleware])`. Runs after all enclosing group middleware immediately before the route handler.

## Execution flow table

The following table traces request execution across middleware layers for both a normal request and early-response short-circuiting:

| Scenario | Global | Outer Group | Nested Group | Route Middleware | Route Handler | Response Source |
| --- | --- | --- | --- | --- | --- | --- |
| **Normal Request** | Executes (`Ok(None)`) | Executes (`Ok(None)`) | Executes (`Ok(None)`) | Executes (`Ok(None)`) | Executes | Route Handler |
| **Early Response at Global** | Returns `Ok(Some(res))` | Skipped | Skipped | Skipped | Skipped | Global Middleware |
| **Early Response at Outer** | Executes (`Ok(None)`) | Returns `Ok(Some(res))` | Skipped | Skipped | Skipped | Outer Group Middleware |
| **Early Response at Nested** | Executes (`Ok(None)`) | Executes (`Ok(None)`) | Returns `Ok(Some(res))` | Skipped | Skipped | Nested Group Middleware |
| **Early Response at Route** | Executes (`Ok(None)`) | Executes (`Ok(None)`) | Executes (`Ok(None)`) | Returns `Ok(Some(res))` | Skipped | Route Middleware |

## Early responses and short-circuiting

- **Short-circuiting**: If any middleware layer returns `Ok(Some(response))`, execution short-circuits immediately. Subsequent middleware layers and the final route handler are completely skipped.
- **Error handling**: Returning `Err(RequestError)` from any middleware halts processing and produces an error response (or 500 internal server error).
- **Post-processing**: Unhandled requests or Method Not Allowed / Not Found scenarios skip group middleware that does not match the request pattern.
