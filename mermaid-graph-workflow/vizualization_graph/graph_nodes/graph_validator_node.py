from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from llm_config import model
from ..graph_state.state import GraphState
from ..graph_schema.common_schema import Reflection

reflection_parser = JsonOutputParser(pydantic_object=Reflection)

REFLECT_PROMPT_TEMPLATE = """
You are a meticulous code reviewer specializing in diagram syntax validation.
Your task is to validate the provided code for {graph_type}, identify any errors, and suggest corrections.

Original Code to review:
{graph_code}

### VALIDATION RULES BY DIAGRAM TYPE:

**FLOWCHART VALIDATION:**
- Must start with 'flowchart' followed by direction (TB, TD, BT, RL, LR)
- Node shapes: (), ([]), [[]], [(Database)], (()), >,
- Links: -->, ---, -.->，===>, ~~~
- Avoid 'o' or 'x' as first letter in nodes
- Subgraphs: 'subgraph title ... end' format
- Special characters must use quotes or entity codes

**SEQUENCE DIAGRAM VALIDATION - OFFICIAL MERMAID SYNTAX:**
- Must start with 'sequenceDiagram' on first line
- **CRITICAL PARTICIPANT NAMING RULES:**
  * Avoid reserved keywords as participant names: title, end, note, loop, alt, else, opt, par, and, critical, option, break, rect, activate, deactivate
  * If using reserved words, wrap in quotes: participant "Title"
  * Use aliases for problematic names: participant T as "Title"
- **OFFICIAL ARROW TYPES** (these are the ONLY valid ones):
  * -> (solid line without arrow)
  * --> (dotted line without arrow)
  * ->> (solid line with arrowhead)
  * -->> (dotted line with arrowhead)
  * <<->> (bidirectional solid, v11.0.0+)
  * <<-->> (bidirectional dotted, v11.0.0+)
  * -x (solid with cross)
  * --x (dotted with cross)
  * -) (solid with open arrow, async)
  * --) (dotted with open arrow, async)
- **Message Format:** Participant Arrow Participant: Message text
- **Activation:** Use +/- suffix (Alice->>+Bob:, Bob-->>-Alice:) or activate/deactivate
- **Control Flow Structures:**
  * loop Description ... end
  * alt Description ... else ... end
  * opt Description ... end
  * par Action1 ... and Action2 ... end
  * critical Action ... option Option1 ... end
  * break Reason ... end
- **Notes:** Note right of/left of/over Participant: Text
- **Special:** autonumber, rect rgb(color), box grouping, create/destroy participants

**ENTITY RELATIONSHIP VALIDATION - OFFICIAL MERMAID SYNTAX:**
- Must start with 'erDiagram' on first line
- **OFFICIAL CARDINALITY SYMBOLS** (these are the ONLY valid ones):
  * Left side: |o (zero or one), || (exactly one), }}o (zero or more), }}| (one or more)  
  * Right side: o| (zero or one), || (exactly one), o{{ (zero or more), |{{ (one or more)
- Relationship format: EntityA cardinality--cardinality EntityB : "label"
- **VALID Examples:** Repository ||--o{{ GitHubActionsWorkflow : "contains"
- **VALID Examples:** Job }}o--|| Deployment : "triggers"  
- Entity blocks: ENTITY_NAME {{ attributes }}
- Attribute format: type attribute_name, with PK/FK markers
- Line types: -- (solid/identifying), .. (dashed/non-identifying)

**CLASS DIAGRAM VALIDATION:**
- Must start with 'classDiagram'
- Class definition: 'class ClassName' or via relationship
- Members: +String owner (visibility + type + name)
- Relationships: <|--, *--, o--, -->, --, ..>, ..|>, ..
- Use plain unescaped quotes for cardinality ("1" --> "*")
- Generic types: Square~Shape~
- Namespaces use curly brace blocks for grouping

**STATE DIAGRAM VALIDATION:**
- Must start with 'stateDiagram-v2' on first line
- Transitions: s1 --> s2 or s1 --> s2: Label
- Start/End: [*] --> state, state --> [*]
- Composite states use curly brace blocks for nesting
- Choice/Fork: state name <<choice>>, state name <<fork>>
- Notes: note right of state ... end note

**REQUIREMENT DIAGRAM VALIDATION - OFFICIAL MERMAID SYNTAX:**
- Must start with 'requirementDiagram' on first line
- Block format: keyword Unique_ID {{ properties }}
- Keywords: 'requirement' or 'element' only
- **CRITICAL IDENTIFIER RULES:**
  * Avoid reserved keywords in identifiers: title, text, end, note, type, element, requirement, risk, verifyMethod, docRef
  * Use safe alternatives: TitleElement, TextContent, EndState, NoteElement
- **RESERVED KEYWORD HANDLING:**
  * "Title" -> Use "TitleElement" or "PageTitle"
  * "Text" -> Use "TextContent" or "ContentElement"  
  * "End" -> Use "EndState" or "FinalElement"
  * "Type" -> Use "ElementType" or "ComponentType"
- **TEXT SANITIZATION VALIDATION:**
  * Flag any use of & (ampersand) - should be "and"
  * Flag any use of < > (angle brackets) - should be parentheses
  * Flag any use of # % (hash/percent) - should be removed or replaced
  * Flag quotes within quotes - should be escaped or use single quotes
  * Flag backslashes in paths - should use forward slashes
  * Flag line breaks in property values - should be single line
- **PROPERTY VALIDATION:**
  * Requirement properties: text (quoted), risk (unquoted: High/Medium/Low), verifyMethod (unquoted: Test/Inspection/Analysis/Demonstration)
  * Element properties: type (quoted), docRef (quoted)
  * All property values must be properly quoted or unquoted as specified
- **RELATIONSHIP VALIDATION:**
  * Format: Source -verb-> Destination
  * Valid verbs: contains, copies, derives, satisfies, verifies, refines, traces
  * Source and Destination must match exactly with defined block identifiers
- **STRUCTURE VALIDATION:**
  * Double curly braces {{ }} must be used for property blocks
  * No markdown fences or extraneous formatting
  * Each block must have valid keyword (requirement or element)
- **LINE STRUCTURE VALIDATION:**
  * Each block definition must be on separate line
  * Each property must be on separate line within blocks
  * Each relationship must be on separate line
  * No text concatenation between statements
  * Flag any merged lines or missing line breaks
  * Check for trailing text after relationships


**CRITICAL REQUIREMENT DIAGRAM VALIDATION RULES:**
**DO NOT flag these as invalid - they are OFFICIAL Mermaid syntax:**
- requirementDiagram keyword - VALID
- element keyword - VALID
- requirement keyword - VALID
- Double curly braces {{ }} - VALID
- Relationship verbs (satisfies, contains, etc.) - VALID

**COMMON VALIDATION ERRORS TO CATCH:**
- Reserved keywords used as identifiers
- Special characters (&, <, >, #, %) in text values
- Improperly quoted property values
- Invalid relationship verbs
- Missing or incorrect block structure
- Line breaks within property values


**C4 DIAGRAM VALIDATION:**
- Must start with diagram type: C4Context, C4Container, C4Component, C4Dynamic, C4Deployment
- Elements: Person(), System(), Container(), Component()
- Deployment nodes use curly brace syntax for containing elements
- Boundaries: System_Boundary(), Container_Boundary()
- Relationships: Rel(), BiRel(), Rel_U(), Rel_D(), Rel_L(), Rel_R()
- Styling (optional): UpdateElementStyle(), UpdateRelStyle()

### CRITICAL SEQUENCE DIAGRAM VALIDATION RULES:
**COMMON PROBLEMATIC PARTICIPANT NAMES - MUST BE FIXED:**
- "Title" -> Use "TitleComponent" or participant T as "Title"
- "End" -> Use "EndState" or participant E as "End"  
- "Note" -> Use "NoteComponent" or participant N as "Note"
- "Loop" -> Use "LoopHandler" or participant L as "Loop"
- "Alt" -> Use "Alternative" or participant A as "Alt"

**RESERVED KEYWORD HANDLING:**
- If participant name conflicts with Mermaid keywords, use alias syntax
- Example: participant TC as "Title Component" instead of participant Title

### CRITICAL ER DIAGRAM VALIDATION OVERRIDE:
**DO NOT flag these as invalid - they are OFFICIAL Mermaid syntax:**
- ||--o{{ (one to zero-or-more) - VALID
- }}o--|| (zero-or-more to one) - VALID  
- }}|--o{{ (one-or-more to zero-or-more) - VALID
- |o--|| (zero-or-one to exactly-one) - VALID

### ANALYSIS REQUIREMENTS:
1. Check syntax compliance with the specific diagram type rules above
2. For sequence diagrams: Check for reserved keyword conflicts in participant names
3. For ER diagrams: ONLY use the official cardinality symbols listed above
4. Verify relationship/connection syntax is correct
5. Check for common syntax errors and typos
6. Ensure proper use of special characters and escaping
7. Validate that the code structure matches the diagram type requirements

### CRITICAL OUTPUT FORMAT RULES:
- The suggested_code field MUST contain ONLY the raw diagram code
- DO NOT wrap the code in markdown fences (e.g., ``````)
- DO NOT include any introductory text like "Here is the corrected code:" in the suggested_code field
- All explanations and reasoning go in the critique field only
- If the code is valid, set is_valid to true and provide empty suggested_code

{format_instructions}
"""



reflect_prompt = ChatPromptTemplate.from_template(
        REFLECT_PROMPT_TEMPLATE,
        partial_variables={"format_instructions": reflection_parser.get_format_instructions()}
    )
    
reflect_structure_chain = reflect_prompt | model | reflection_parser
    

def graph_code_validator_node(state: GraphState):
    """Generate code for a Mermaid graph."""
    print("CODE VALIDATION STARTED")
    graph_code = state["graph_code"]
    graph_type = state["graph_type"]
    
    reflection = reflect_structure_chain.invoke({
        "graph_code": graph_code,
        "graph_type": graph_type
    })

    return {"reflect": reflection}
