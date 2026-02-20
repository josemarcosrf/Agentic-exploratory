"""MCP (Model Context Protocol) client integration for Pydantic AI agents using FastMCP."""

import os
from typing import Any

from fastmcp import Client
from pydantic import Field, create_model
from pydantic_ai import RunContext


class MCPClient:
    """Client for connecting to external MCP servers and integrating tools with Pydantic AI."""

    def __init__(
        self,
        server_url: str | None = None,
    ) -> None:
        """Initialize MCP client for external server.

        Args:
            server_url: URL of the external MCP server (e.g., http://localhost:8000)
        """
        self.server_url = server_url or os.getenv("MCP_SERVER_URL")
        self.client = None
        self.tools = {}  # Store tools dict for lookup

    async def list_tools(self) -> list[dict[str, Any]]:
        """List all available tools from the MCP server.

        Returns:
            List of tool definitions
        """

        async with Client(self.server_url) as client:
            tools_response = await client.list_tools()
            tools_list = []

            for tool in tools_response:
                input_schema = tool.inputSchema if hasattr(tool, "inputSchema") else {}
                tool_def = {
                    "name": tool.name,
                    "description": tool.description or "",
                    "input_schema": input_schema,
                }
                tools_list.append(tool_def)
                # Store for later use by create_pydantic_tool
                self.tools[tool.name] = tool_def

            return tools_list

    async def call_tool(self, tool_name: str, arguments: dict[str, Any]) -> str | list[str]:
        """Call a tool on the MCP server.

        Args:
            tool_name: Name of the tool to call
            arguments: Arguments to pass to the tool

        Returns:
            Tool execution result as string or list of strings
        """

        async with Client(self.server_url) as client:
            result = await client.call_tool(
                name=tool_name,
                arguments=arguments,
            )

            # Extract content from result
            if isinstance(result, dict):
                # Return the content if it's in the expected format
                if "content" in result:
                    content = result["content"]
                    if isinstance(content, list) and len(content) > 0:
                        return content[0].get("text", str(content[0]))
                    return str(content)
                return str(result)

            return str(result)

    def create_pydantic_tool(self, tool_name: str) -> callable:
        """Create a Pydantic AI compatible tool from an MCP tool.

        Args:
            tool_name: Name of the MCP tool

        Returns:
            Callable that can be used as a Pydantic AI tool
        """
        if tool_name not in self.tools:
            msg = f"Tool '{tool_name}' not found. Available tools: {list(self.tools.keys())}"
            raise ValueError(msg)

        tool_def = self.tools[tool_name]
        input_schema = tool_def.get("input_schema", {})
        description = tool_def["description"]

        # Build dynamic Pydantic model from JSON schema
        if input_schema and "properties" in input_schema:
            # Convert JSON schema types to Python types
            type_mapping = {
                "string": (str, ...),
                "integer": (int, ...),
                "number": (float, ...),
                "boolean": (bool, ...),
                "object": (dict, ...),
                "array": (list, ...),
            }

            fields = {}
            required = input_schema.get("required", [])

            # First, create nested models for any $defs
            nested_models = {}
            if "$defs" in input_schema:
                for def_name, def_schema in input_schema["$defs"].items():
                    if "properties" in def_schema:
                        nested_fields = {}
                        nested_required = def_schema.get("required", [])
                        for nested_param_name, nested_param_info in def_schema[
                            "properties"
                        ].items():
                            # Handle anyOf, oneOf, allOf schemas
                            nested_json_type = None
                            if "type" in nested_param_info:
                                nested_json_type = nested_param_info["type"]
                            elif "anyOf" in nested_param_info:
                                # Extract the first non-null type from anyOf
                                for option in nested_param_info["anyOf"]:
                                    if "type" in option and option["type"] != "null":
                                        nested_json_type = option["type"]
                                        break
                            elif "oneOf" in nested_param_info:
                                # Extract the first type from oneOf
                                if (
                                    nested_param_info["oneOf"]
                                    and "type" in nested_param_info["oneOf"][0]
                                ):
                                    nested_json_type = nested_param_info["oneOf"][0]["type"]

                            if not nested_json_type:
                                nested_json_type = "string"  # fallback

                            nested_param_desc = nested_param_info.get("description", "")
                            nested_python_type, nested_default_val = type_mapping.get(
                                nested_json_type, (str, ...)
                            )
                            nested_default = (
                                nested_default_val if nested_param_name in nested_required else None
                            )
                            nested_fields[nested_param_name] = (
                                nested_python_type,
                                Field(default=nested_default, description=nested_param_desc),
                            )
                        nested_models[def_name] = create_model(def_name, **nested_fields)

            for param_name, param_info in input_schema["properties"].items():
                json_type = param_info.get("type", "string")
                param_desc = param_info.get("description", "")

                # Handle nested objects with $ref
                if "$ref" in param_info:
                    # Extract the reference name (e.g., "#/$defs/EmailExtractionConfig" -> "EmailExtractionConfig")
                    ref_path = param_info["$ref"]
                    ref_name = ref_path.split("/")[-1]
                    if ref_name in nested_models:
                        python_type = nested_models[ref_name]
                        default = ... if param_name in required else None
                    else:
                        # Fallback to dict if ref not found
                        python_type = dict
                        default = ... if param_name in required else None
                else:
                    python_type, default_val = type_mapping.get(json_type, (str, ...))
                    default = default_val if param_name in required else None

                fields[param_name] = (python_type, Field(default=default, description=param_desc))

            # Create dynamic Pydantic model
            InputModel = create_model(f"{tool_name}_Input", **fields)  # noqa: N806

            # Build function signature dynamically with explicit parameters
            # This is needed so Pydantic AI can properly introspect the tool
            param_defs = []
            param_names = []
            for field_name, (field_type, field_info) in fields.items():
                param_names.append(field_name)
                # Create parameter with proper type annotation and default
                if field_info.default is ...:
                    # Required parameter
                    param_defs.append(f"{field_name}: {field_type.__name__}")
                else:
                    # Optional parameter
                    param_defs.append(f"{field_name}: {field_type.__name__} = None")

            params_str = ", ".join(param_defs)
            param_names_str = ", ".join(f'"{name}": {name}' for name in param_names)

            # Create the function dynamically with proper signature
            func_code = f"""
async def tool_function(ctx: RunContext[Any], {params_str}) -> str:
    '''Execute the MCP tool.'''
    kwargs = {{{param_names_str}}}
    # Validate inputs using the model
    validated = InputModel(**kwargs)
    # Convert to dict for MCP call
    arguments = validated.model_dump(exclude_none=True)
    result = await self.call_tool(tool_name, arguments)
    if isinstance(result, list):
        return "\\n".join(str(r) for r in result)
    return str(result) if result is not None else ""
"""

            # Execute the function code to create the function
            exec_globals = {
                "RunContext": RunContext,
                "Any": Any,
                "InputModel": InputModel,
                "self": self,
                "tool_name": tool_name,
            }
            # Add type references for nested models
            for type_name, type_class in nested_models.items():
                exec_globals[type_name] = type_class
            # Add primitive types
            exec_globals["str"] = str
            exec_globals["int"] = int
            exec_globals["float"] = float
            exec_globals["bool"] = bool
            exec_globals["dict"] = dict
            exec_globals["list"] = list

            exec(func_code, exec_globals)
            tool_function = exec_globals["tool_function"]
        else:
            # No schema, accept any kwargs
            async def tool_function(_: RunContext[Any], **kwargs: dict[str, Any]) -> str:
                """Execute the MCP tool."""
                result = await self.call_tool(tool_name, kwargs)
                if isinstance(result, list):
                    return "\n".join(str(r) for r in result)
                return str(result) if result is not None else ""

        tool_function.__name__ = tool_name
        tool_function.__doc__ = description

        return tool_function


async def get_mcp_tools(
    server_url: str | None = None,
) -> tuple[MCPClient, list[callable]]:
    """Convenience function to connect to MCP server and get all tools.

    Args:
        server_url: URL of the external MCP server

    Returns:
        Tuple of (MCPClient instance, list of Pydantic AI tool functions)
    """
    client = MCPClient(server_url=server_url)

    # List all available tools (populates client.tools)
    await client.list_tools()

    # Create Pydantic AI tool functions for all available tools
    tool_functions = [client.create_pydantic_tool(tool_name) for tool_name in client.tools]

    return client, tool_functions
