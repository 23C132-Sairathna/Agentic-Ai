# Java Compiler MCP Server

This is a Model Context Protocol (MCP) server that provides tools for compiling and executing Java code. It exposes the system's `javac` and `java` commands to MCP clients.

## Prerequisites

- **Node.js**: Ensure you have Node.js installed.
- **Java Development Kit (JDK)**: You must have a JDK installed, and the `javac` and `java` commands must be available in your system's PATH.

## Installation

1. Install dependencies:
   ```bash
   npm install
   ```

## Build

Compile the TypeScript source code:
```bash
npm run build
```

## Running the Server

You can start the server directly:
```bash
npm start
```

## Configuration

To use this with an MCP client (like Claude Desktop or any other MCP-compliant application), configure it to run the built server.

Add the following to your MCP settings configuration (typically `claude_desktop_config.json` for Claude Desktop):

```json
{
  "mcpServers": {
    "java-compiler": {
      "command": "node",
      "args": ["/absolute/path/to/java-compiler-mcp/dist/index.js"]
    }
  }
}
```

**Important**: Replace `/absolute/path/to/java-compiler-mcp` with the actual absolute path to this directory on your machine.

## Available Tools

This server provides the following tools:

### `compile`
Compiles Java code using `javac`.
- **Arguments**: `args` (string) - Command line arguments passed to `javac`.
- **Example usage**: passing `Test.java` will run `javac Test.java`.

### `run`
Runs Java code using `java`.
- **Arguments**: `args` (string) - Command line arguments passed to `java`.
- **Example usage**: passing `Test` will run `java Test`.

### `set_cwd`
Changes the current working directory for subsequent commands (`compile` and `run`).
- **Arguments**: `path` (string) - The absolute or relative path to the directory.
- **Example usage**: passing `test` or `/Users/username/project/src` will change execution context to that folder.

