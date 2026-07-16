/**
 * Placeholder MCP resource URI definitions for FinSight AI.
 *
 * Resources let an MCP client "read" FinSight data (as opposed to tools,
 * which take actions). Each URI template maps to a read-only backend
 * endpoint. Not yet registered with an MCP server instance.
 */

export interface ResourceStub {
  uriTemplate: string;
  description: string;
  backendEndpoint: string;
}

export const RESOURCE_STUBS: ResourceStub[] = [
  {
    uriTemplate: "finsight://companies/{ticker}",
    description: "Company profile: name, sector, industry, description, market cap.",
    backendEndpoint: "GET /api/companies/{ticker}",
  },
  {
    uriTemplate: "finsight://companies/{ticker}/documents",
    description: "List of uploaded and processed documents for a company.",
    backendEndpoint: "GET /api/companies/{ticker}/documents",
  },
  {
    uriTemplate: "finsight://companies/{ticker}/risks",
    description: "Most recently generated risk signals for a company.",
    backendEndpoint: "GET /api/companies/{ticker}/risks",
  },
  {
    uriTemplate: "finsight://companies/{ticker}/memos",
    description: "Saved investment memos for a company.",
    backendEndpoint: "GET /api/companies/{ticker}/memos",
  },
  {
    uriTemplate: "finsight://companies/{ticker}/metrics",
    description: "Latest financial metrics snapshot for a company.",
    backendEndpoint: "GET /api/companies/{ticker}/metrics",
  },
];
