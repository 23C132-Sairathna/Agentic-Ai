#!/usr/bin/env node
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
    CallToolRequestSchema,
    ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import { z } from "zod";
import { exec } from "child_process";
import { promisify } from "util";
import * as fs from "fs/promises";
import * as path from "path";

const execAsync = promisify(exec);

let currentWorkingDir = process.cwd();

const server = new Server(
    {
        name: "java-compiler-mcp",
        version: "1.0.0",
    },
    {
        capabilities: {
            tools: {},
        },
    }
);

server.setRequestHandler(ListToolsRequestSchema, async () => {
    return {
        tools: [
            {
                name: "compile",
                description: "Compile Java code using javac. Takes command line arguments.",
                inputSchema: zodToJsonSchema(
                    z.object({
                        args: z.string().describe("Command line arguments for javac"),
                    })
                ),
            },
            {
                name: "run",
                description: "Run Java code using java. Takes command line arguments.",
                inputSchema: zodToJsonSchema(
                    z.object({
                        args: z.string().describe("Command line arguments for java"),
                    })
                ),
            },
            {
                name: "set_cwd",
                description: "Change the current working directory for subsequent commands.",
                inputSchema: {
                    type: "object",
                    properties: {
                        path: {
                            type: "string",
                            description: "The path to change the directory to (absolute or relative)",
                        },
                    },
                    required: ["path"],
                },
            },
        ],
    };
});

server.setRequestHandler(CallToolRequestSchema, async (request) => {
    switch (request.params.name) {
        case "compile": {
            const args = String(request.params.arguments?.args || "");
            try {
                const { stdout, stderr } = await execAsync(`javac ${args}`, { cwd: currentWorkingDir });
                return {
                    content: [
                        {
                            type: "text",
                            text: stdout + (stderr ? "\nstderr:\n" + stderr : ""),
                        },
                    ],
                };
            } catch (error: any) {
                return {
                    content: [
                        {
                            type: "text",
                            text: `Error executing javac:\n${error.message}\n${error.stderr || ""}`,
                        },
                    ],
                    isError: true,
                };
            }
        }
        case "run": {
            const args = String(request.params.arguments?.args || "");
            try {
                const { stdout, stderr } = await execAsync(`java ${args}`, { cwd: currentWorkingDir });
                return {
                    content: [
                        {
                            type: "text",
                            text: stdout + (stderr ? "\nstderr:\n" + stderr : ""),
                        },
                    ],
                };
            } catch (error: any) {
                return {
                    content: [
                        {
                            type: "text",
                            text: `Error executing java:\n${error.message}\n${error.stderr || ""}`,
                        },
                    ],
                    isError: true,
                };
            }
        }
        case "set_cwd": {
            const args = request.params.arguments as { path: string };
            const newPath = String(args?.path || "");
            try {
                const resolvedPath = path.isAbsolute(newPath)
                    ? newPath
                    : path.resolve(currentWorkingDir, newPath);

                const stats = await fs.stat(resolvedPath);
                if (!stats.isDirectory()) {
                    throw new Error("Path is not a directory");
                }

                currentWorkingDir = resolvedPath;
                return {
                    content: [
                        {
                            type: "text",
                            text: `Successfully changed working directory to: ${currentWorkingDir}`,
                        },
                    ],
                };
            } catch (error: any) {
                return {
                    content: [
                        {
                            type: "text",
                            text: `Error changing directory:\n${error.message}`,
                        },
                    ],
                    isError: true,
                };
            }
        }
        default:
            throw new Error("Unknown tool");
    }
});

// Helper to convert Zod schema to JSON schema
function zodToJsonSchema(schema: z.ZodType<any>) {
    // Simple implementation for our specific needs
    // In a real app, you might use zod-to-json-schema package
    // specific logic for this simple case:
    return {
        type: "object",
        properties: {
            args: {
                type: "string",
                description: "Command line arguments",
            },
        },
        required: ["args"],
    };
}

const transport = new StdioServerTransport();
await server.connect(transport);
