# \# Agent Registry and I/O Contracts

# 

# \## Overview

# 

# The ESG-IntelliAI platform uses a registry-driven, sequential multi-agent workflow.

# 

# The machine-readable agent registry is maintained in `agents/registry.py`. Each registered agent defines its identifier, name, expected inputs, outputs, and associated tools.

# 

# The orchestrator executes the registered workflow and records execution status, timestamps, and errors.

# 

# \## Registered Agents

# 

# | Agent | Responsibility | Expected Output |

# |---|---|---|

# | 1. Orchestrator | Coordinates the workflow and tracks execution | Workflow status and execution trace |

# | 2. Planner | Inspects the document and plans processing | Processing plan |

# | 3. Document Extraction | Extracts text, tables, and document information | Extracted document data |

# | 4. Research | Organizes extracted information for analysis | Research findings |

# | 5. Web Search | Supports optional external information search | Search evidence |

# | 6. Web Scraping | Supports retrieval of relevant web content | Scraped content and source details |

# | 7. ESG Mapping | Identifies and maps ESG-related metrics | Metric candidates |

# | 8. Hybrid RAG | Retrieves relevant evidence using keyword and TF-IDF similarity | Evidence passages and metadata |

# | 9. Calculation | Performs configured ESG calculations | Calculation results |

# | 10. Compliance | Checks disclosure presence against configured rules | Compliance findings |

# | 11. Verification | Checks extracted information and identifies potential conflicts | Verification results |

# | 12. Report Generation | Produces the final structured report | JSON/Markdown report |

# 

# \## Common Workflow Inputs

# 

# \- Uploaded document path

# \- Extracted document content

# \- Questionnaire questions

# \- Metric candidates

# \- Retrieved evidence

# \- Calculation inputs

# 

# \## Common Workflow Outputs

# 

# \- Document extraction results

# \- ESG metric candidates

# \- Retrieved evidence

# \- Calculation results

# \- Compliance findings

# \- Conflict information

# \- Final report

# \- Agent execution trace

# 

# \## Execution Monitoring

# 

# The workflow records:

# 

# \- Agent identifier and name

# \- Execution status

# \- Start and end timestamps

# \- Error information when execution fails

# 

# \## Important Implementation Notes

# 

# \- The registry provides a centralized definition of agent roles and their contracts.

# \- Agents execute through a fixed, sequential pipeline.

# \- Web search and scraping are optional and depend on network availability.

# \- The current implementation is a working prototype, not a fully autonomous agent orchestration framework.

# \- Automatic workflow recovery and dependency-based scheduling are not implemented.	

