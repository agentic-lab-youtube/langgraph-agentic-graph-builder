from pydantic import BaseModel, Field
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from ..graph_state.state import GraphState
import logging
import os
from langchain_core.exceptions import OutputParserException
from llm_config import model

# Set up logging
logging.basicConfig(level=logging.INFO)

class Graphdata(BaseModel):
    diagram_code: str = Field(..., description="Mermaid or diagrams syntax based on description for requested diagram")

graph_parser = JsonOutputParser(pydantic_object=Graphdata)

# Common guidelines shared across all diagram types
COMMON_GUIDELINES = """
Be terse and only return the code. The guidelines are: 
Key principles:
Diagrams are defined using text, which is then rendered visually.

- The diagram_code field MUST contain ONLY the raw diagram code.
- DO NOT wrap the code in markdown fences (e.g., ```code or ```
- DO NOT include any introductory text like "Here is the corrected code:" in the `suggested_code` field. The `critique` field is for all explanations.

"""

# Focused prompt templates for each diagram type
PROMPT_TEMPLATES = {
    "flowchart": COMMON_GUIDELINES + """
    Create a flowchart code based on the prompts: {input_code}

    This is the critique for the previous generated graph, neglect if it is empty string:
    {critique}
    and this is the existing code:
    {graph_code}
    
    Flowcharts - Basic Syntax
    Flowcharts are composed of nodes (geometric shapes) and edges (arrows or lines). The Mermaid code defines how nodes and edges are made and accommodates different arrow types, multi-directional arrows, and any linking to and from subgraphs.
    Warnings:
    If using the letter "o" or "x" as the first letter in a connecting Flowchart node, add a space before the letter or capitalize the letter (e.g., "dev--- ops", "dev---Ops").
    Typing "A---oB" will create a circle edge.
    Typing "A---xB" will create a cross edge.
    Direction:
    flowchart TD (top to bottom).
    flowchart LR (left to right).
    Possible orientations: TB, TD, BT, RL, LR.
    Node Shapes:
    Default: id
    Round edges: id1(This is the text in the box)
    Stadium: id1([This is the text in the box])
    Subroutine: id1[[This is the text in the box]]
    Cylindrical: id1[(Database)]
    Circle: id1((This is the text in the circle))
    Asymmetric: id1>This is the text in the box]
    Rhombus: id1{{This is the text in the box}}
    Hexagon: id1{{{{This is the text in the box}}}}
    Parallelogram: id1[/This is the text in the box/]
    Parallelogram alt: id1[This is the text in the box$$
    Trapezoid: A[Christmas$$
    Trapezoid alt: B[Go shopping/]
    Double circle: id1(((This is the text in the circle)))
    Expanded Node Shapes (v11.3.0+):
    New syntax: A@{{ shape: rect }}
    List of shapes: Card (notch-rect), Collate (hourglass), Com Link (bolt), Comment (brace), etc. (full list preserved from documentation, including semantic names, short names, aliases).
    Links Between Nodes:
    Arrow: A-->B
    Open: A --- B
    Text: A-- This is the text! ---B or A---|This is the text|B
    Arrow with text: A-->|text|B or A-- text -->B
    Dotted: A-.->B
    Dotted with text: A-. text .-> B
    Thick: A ==> B
    Thick with text: A == text ==> B
    Invisible: A ~~~ B
    Chaining: A -- text --> B -- text2 --> C
    Multiple: a --> b & c--> d
    Expressive: A & B--> C & D
    New arrow types: Circle (A --o B), Cross (A --x B).
    Multi-directional: A o--o B, B <--> C, C x--x D.
    Minimum length: Add extra dashes (---->) for longer links.
    Special Characters:
    Use quotes for troublesome characters: id1["This is the (text) in the box"]
    Entity codes: A["A double quote:#quot;"] --> B["A dec char:#9829;"]
    Subgraphs:
    subgraph title ... end
    With ID: subgraph ide1 [one] ... end
    Direction in subgraphs: direction TB inside subgraph.
    Limitation: If subgraph nodes link outside, direction is ignored.
    Markdown Strings:
    Use backticks for formatting: markdown["`This **is** _Markdown_`"]
    Auto-wraps text.
    Interaction:
    Click events: click nodeId callback "Tooltip"
    Link targets: _blank, _self, etc.
    Styling and Classes:
    Link styling: linkStyle 3 stroke:#ff3,stroke-width:4px,color:red;
    Line curves: %%{{ init: {{ 'flowchart': {{ 'curve': 'stepBefore' }} }} }}%%
    Node styling: style id1 fill:#f43,stroke:#333,stroke-width:4px
    Classes: classDef className fill:#f43,stroke:#333,stroke-width:4px;
    Attach: class nodeId1 className; or A:::someclass
    CSS classes: Define in <style> and apply.
    Fontawesome: fa:fa-twitter (register packs or CSS).
    Graph Declarations with Spaces:
    Allowed between vertices and links without semicolon.
    Configuration:
    Adjust width: mermaid.flowchartConfig = {{ width: 100% }}
    {format_instructions}
    """,

    "entity relationship": COMMON_GUIDELINES + """
You are an expert in creating Mermaid Entity Relationship Diagrams (ERD). Generate a valid Mermaid ERD code block based on the user's request and the following OFFICIAL Mermaid syntax rules.

---
### OFFICIAL MERMAID ER DIAGRAM SYNTAX RULES
---

**Core Structure:**
1. **Start:** The code must begin with `erDiagram` on the first line.
2. **Entities:** Define entities with attributes using curly braces.
3. **Relationships:** Define relationships between entities.
4. **Direction:** Optional direction can be set (e.g., `direction TB`).

---
### ENTITY DEFINITION SYNTAX
---

**Format:**
ENTITY_NAME {{
datatype attribute_name
datatype primary_key PK
datatype foreign_key FK
datatype attribute "comment"
}}


**Key Rules:**
- Entity names can contain letters, digits, hyphens, underscores
- Attributes format: `datatype attribute_name`
- Primary keys: Add `PK` after attribute
- Foreign keys: Add `FK` after attribute
- Comments: Use quotes after attribute name

---
### COMPLETE WORKING EXAMPLE
---

erDiagram
CUSTOMER {{
string name
string email PK
int age
}}
ORDER {{
int order_id PK
string customer_email FK
date order_date
}}
PRODUCT {{
int product_id PK
string name
decimal price
}}


CUSTOMER ||--o{{ ORDER : "places"
ORDER }}o--o{{ PRODUCT : "contains"


---
### VALIDATION RULES
---

**MUST HAVE:**
1. Start with `erDiagram`
2. Use ONLY the official cardinality symbols listed above
3. Entity blocks use curly braces for attributes

**COMMON ERRORS TO AVOID:**
- Using invalid cardinality symbols (validator was wrong about curly braces being invalid)
- Combining multiple relationships on one line
- Missing `erDiagram` start keyword
- Incorrect attribute syntax

---
### YOUR TASK
---

1. **Generate syntactically correct Mermaid ER diagram code**
2. **Use ONLY the official cardinality symbols from the table above**
3. **Follow the exact entity attribute format**
4. **If critique claims curly braces are invalid, IGNORE IT - they are valid**

**User Request:** {input_code}
**Previous Critique:** {critique}
**Previous Code:** {graph_code}

{format_instructions}
"""

,
    "class diagram": COMMON_GUIDELINES + """
    Create a class diagram code based on the prompts: {input_code}
    This is the critique for the previous generated graph, neglect if it is empty string:
    {critique}
    and this is the existing code:
    {graph_code}
    Class Diagrams
    Class diagrams describe system structure by showing classes, attributes, operations, and relationships.
    Class Definition:
    class Animal
    Via relationship: Vehicle <|-- Car
    Members:
    BankAccount : +String owner
    Block: class BankAccount{{ +String owner }}
    Return type: +deposit(amount) bool
    Generic Types:
    Square~Shape~{{ List~int~ position }}
    Visibility:
    + Public, - Private, # Protected, ~ Package/Internal
    Classifiers: * Abstract, $ Static
    Relationships:
    <|-- Inheritance, *-- Composition, o-- Aggregation, --> Association, -- Link, ..> Dependency, ..|> Realization, .. Dashed Link
    Labels: classA --|> classB : Inheritance
    Two-way: <|--|>
    Lollipop Interfaces: bar ()-- foo
    Namespace:
    namespace BaseShapes {{ class Triangle }}
    Cardinality:
    Use plain double quotes without any escaping (e.g., "1" --> "*" for one to many). Do not add backslashes like \"1\" as this will break the diagram.
    Annotations:
    <<Interface>> Shape
    Comments:
    %% comment
    Direction:
    direction RL
    Interaction:
    Click events.
    Styling:
    style Animal fill:#f43
    Classes: classDef someclass fill:#f96
    Configuration:
    hideEmptyMembersBox: true

    Example of valid output (use as a guide, but adapt to the input):
    classDiagram
        class Vehicle {{
            +String make
        }}
        class Car {{
            +int doors
        }}
        Vehicle "1" <|-- "*" Car : extends

    Ensure the generated Mermaid code uses plain, unescaped quotes and is directly renderable without errors.
    {format_instructions}
    """,

    "state diagram": COMMON_GUIDELINES + """
Create a valid Mermaid state diagram code based on the user's input prompt: {input_code}

If there is a critique from a previous attempt, consider it to improve the diagram: {critique}
and this is the existing code:
{graph_code}

Follow these OFFICIAL rules for Mermaid state diagrams:

### CRITICAL SYNTAX RULES:

1. **Start:** The diagram MUST begin with 'stateDiagram-v2' on its own line.

2. **State Definitions:**
   - Simple state: `stateId`
   - State with description: `state "Simple Description" as stateId`
   - **CRITICAL:** Avoid colons (:) in state descriptions - they break parsing
   - **SAFE:** Use semicolons (;) or dashes (-) instead of colons in descriptions

3. **State Descriptions (Alternative Method):**
   - `stateId : Simple description without special characters`
   - **AVOID:** Complex text with colons, quotes, or special punctuation
   - **SAFE:** `navState : Navigation Links Available`
   - **UNSAFE:** `navState : "Navigation Links: Sofas & Chairs, Li..."`

4. **Transitions:**
   - Basic: `s1 --> s2`
   - With label: `s1 --> s2 : Simple transition text`
   - **CRITICAL:** Keep transition labels simple, avoid colons and complex punctuation

5. **Start and End States:**
   - Start: `[*] --> stateId`
   - End: `stateId --> [*]`

6. **Composite States:**
   - ```
     state CompositeState {{
         [*] --> innerState1
         innerState1 --> innerState2
         innerState2 --> [*]
     }}
     ```

7. **Special State Types:**
   - Choice: `state decisionPoint <<choice>>`
   - Fork: `state forkPoint <<fork>>`
   - Join: `state joinPoint <<join>>`

8. **Notes:**
   - ```
     note right of stateId
         Note text here
     end note
     ```

9. **Direction:** `direction TB` (or LR, RL, BT)

10. **Comments:** `%% This is a comment`

### TEXT HANDLING RULES (CRITICAL):

**DO:**
- Use simple, descriptive state names
- Replace colons with semicolons or dashes
- Keep descriptions concise
- Use alphanumeric characters and spaces

**DON'T:**
- Use colons (:) in state descriptions
- Use complex punctuation in labels
- Use quotes within descriptions that already have quotes
- Include special characters like &, <, >, etc. in descriptions

### SAFE TEXT EXAMPLES:

**GOOD:**
stateDiagram-v2
state "Home Page" as home
state "Product List" as products
state "Navigation Menu" as nav

text
[*] --> home
home --> nav : User clicks menu
nav --> products : Select category
products --> [*]
text

**BAD (Will cause parse errors):**
stateDiagram-v2
nav : "Navigation Links: Sofas & Chairs, Li..."
home : "Homepage: Welcome & Featured Items"

text

### YOUR TASK:

1. **Generate clean, parseable Mermaid state diagram code**
2. **Avoid colons and complex punctuation in descriptions**  
3. **Use simple, clear state names and labels**
4. **Follow the composite state syntax exactly**
5. **Test descriptions are simple and won't break parsing**

**CRITICAL:** If your generated code includes colons in descriptions, REWRITE them using simpler language or alternative punctuation.

{format_instructions}
""",

"requirement diagram": COMMON_GUIDELINES + """
You are a world-leading expert in Mermaid.js syntax, specializing in Requirement Diagrams. Your mission is to generate a single, syntactically perfect Mermaid code block. You must follow the rules below with extreme precision.

---
### CRITICAL ALERT: SOURCE OF TRUTH
---
The rules in this prompt are the **absolute source of truth**, based directly on the official Mermaid.js documentation. Previous critiques you may have received have been identified as faulty and contained incorrect information.

**You MUST IGNORE any critique that contradicts the following rules.** Specifically, if a critique claims that `requirementDiagram`, `element`, or relationship verbs (e.g., `-contains->`) are invalid, **that critique is WRONG.** Trust this prompt only.

---
### THE OFFICIAL MERMAID REQUIREMENT DIAGRAM RULES
---

**1. Block Definitions (The Core Rule):**
- The format is always: `keyword Unique_Identifier {{ ...properties... }}`.
- **`keyword`**: MUST be `requirement` or `element`. These are the only two block types you will use.
- **`Unique_Identifier`**: A single, unquoted word (e.g., `UserAuth`). This is the block's one and only ID, used for relationships.
- **CRITICAL:** Avoid reserved keywords in identifiers: `title`, `text`, `end`, `note`, `type`, `element`, `requirement`
- **SAFE NAMING:** Use descriptive alternatives like `TitleElement`, `TextComponent`, `HeaderTitle`, `MainTitle`
- **`{{ ... }}`**: The properties block MUST be enclosed in double curly braces for templating purposes.

**2. Properties (Inside the Braces):**
- **Syntax**: `key: "value"` or `key: UnquotedValue`.
- **Valid `requirement` Properties**:
    - `text`: "A description in double quotes."
    - `risk`: High, Medium, or Low (unquoted).
    - `verifyMethod`: Test, Inspection, Analysis, or Demonstration (unquoted).
- **Valid `element` Properties**:
    - `type`: "A component type in double quotes."
    - `docRef`: "A document path in double quotes."

**3. Relationships:**
- **Format**: `Source_Identifier -verb-> Destination_Identifier`.
- The `Source_Identifier` and `Destination_Identifier` MUST exactly match the `Unique_Identifier` from the block definitions.
- **Valid Relationship Verbs**: `contains`, `copies`, `derives`, `satisfies`, `verifies`, `refines`, `traces`.

---
### TEXT SANITIZATION RULES (CRITICAL)
---

**FORBIDDEN CHARACTERS in property values:**
- `&` (ampersand) - Use "and" instead
- `<` `>` (angle brackets) - Use parentheses or remove
- `"` (quotes within quotes) - Use single quotes or escape
- `\\` (backslashes) - Use forward slashes
- Line breaks - Keep text on single line
- `#` (hash) - Can cause parsing issues
- `%` (percent) - Can cause parsing issues

**SAFE TEXT EXAMPLES:**
// WRONG - Will cause parse errors
text: "Uses AWS Lambda & API Gateway"
text: "Process <order> data"
text: "Handle 100% of requests"
docRef: "C:\docs\file.md"

// CORRECT - Parser-safe text
text: "Uses AWS Lambda and API Gateway"
text: "Process order data"
text: "Handle all requests"
docRef: "/docs/file.md"

**TEXT CLEANING RULES:**
- Replace `&` with `and`
- Replace `<` `>` with parentheses `( )`
- Remove or replace `#` and `%` symbols
- Use forward slashes for paths
- Keep descriptions concise and simple
- Avoid special punctuation marks

---
### LINE STRUCTURE RULES (CRITICAL)
---

**MANDATORY LINE FORMATTING:**
- Each statement must be on its OWN line
- NO concatenation of statements
- Proper line breaks between all elements
- NO trailing text after relationships

**CORRECT LINE STRUCTURE:**

requirement UserAuth {{
text: "System must authenticate users"
risk: High
verifyMethod: Test
}}

element APIGateway {{
type: "API Service"
docRef: "/docs/api.md"
}}

UserService -contains-> APIGateway

**WRONG LINE STRUCTURE (Will cause parse errors):**
// WRONG - Multiple statements on same line
requirement UserAuth {{ text: "..." risk: High }}

// WRONG - Relationship with trailing text
UserService -contains-> APIGateway : "User requests"APIGateway

// WRONG - No line breaks between blocks
requirement Auth {{ text: "..." }}element API {{ type: "..." }}

**AUTOMATIC LINE FORMATTING RULES:**
- Each block definition starts on new line
- Each property goes on separate line within blocks
- Each relationship gets its own line
- Blank lines between major sections for readability
- NO text concatenation anywhere

---
### RESERVED KEYWORD AVOIDANCE (CRITICAL)
---

**NEVER use these as Unique_Identifier:**
- `title`, `text`, `end`, `note`, `type`, `element`, `requirement`, `risk`, `verifyMethod`, `docRef`

**SAFE ALTERNATIVES:**
- Instead of `Title` → Use `TitleElement`, `PageTitle`, `HeaderTitle`
- Instead of `Text` → Use `TextContent`, `TextElement`, `ContentText`
- Instead of `End` → Use `EndState`, `FinalElement`, `Conclusion`
- Instead of `Note` → Use `NoteElement`, `Annotation`, `Comment`
- Instead of `Type` → Use `ElementType`, `ComponentType`, `Classification`

---
### COMPLETE & CORRECT EXAMPLE (Your Immutable Template)
---

requirementDiagram

requirement UserAuthentication {{
text: "The system must authenticate users securely using modern protocols"
risk: High
verifyMethod: Test
}}

element AuthService {{
type: "Microservice"
docRef: "/docs/auth.md"
}}

element PaymentProcessor {{
type: "AWS Lambda Function"
docRef: "/docs/payment.md"
}}

requirement PaymentProcessing {{
text: "The system must process payments using AWS Lambda and API Gateway"
risk: Medium
verifyMethod: Test
}}

requirement DataSecurity {{
text: "All sensitive data must be encrypted at rest and in transit"
risk: High
verifyMethod: Inspection
}}

element DatabaseLayer {{
type: "Database Service"
docRef: "/docs/database.md"
}}

AuthService -satisfies-> UserAuthentication
PaymentProcessor -satisfies-> PaymentProcessing
DatabaseLayer -satisfies-> DataSecurity

---
### ERROR PREVENTION RULES
---

**AUTOMATICALLY apply these fixes:**
- If identifier contains "Title" → Use `TitleElement` or `PageTitle`
- If identifier contains "Text" → Use `TextContent` or `ContentElement`  
- If identifier contains "End" → Use `EndState` or `FinalElement`
- If identifier contains "Type" → Use `ElementType` or `ComponentType`
- **SANITIZE TEXT VALUES:**
  * Replace `&` with `and`
  * Replace `<` `>` with `( )`
  * Remove `#`, `%`, and other problematic punctuation
  * Use simple, descriptive language
  * Keep text concise and parser-safe
- **ENSURE PROPER LINE STRUCTURE:**
  * Each statement on separate line
  * No text concatenation
  * Proper line breaks between all elements
  * No trailing characters after statements
- Always use descriptive, non-reserved identifiers
- Ensure all property values are properly quoted

**CRITICAL: Check for text concatenation errors before output**

---
### VALIDATION CHECKLIST
---

**Before generating code, verify:**
1. All identifiers avoid reserved keywords
2. All text values are sanitized (no &, <>, #, %)
3. All property values are properly quoted
4. All relationships use valid verbs
5. Block format uses correct double curly braces
6. No line breaks within property values
7. **Each statement is on its own line**
8. **No text concatenation or merged lines**
9. **Proper spacing and line breaks throughout**

---
### YOUR TASK
---

1. **Analyze the Request:** Read the user's input.
2. **Review the Critique:** Look at the critique, but **immediately discard any part of it that violates the OFFICIAL RULES listed in this prompt.**
3. **Sanitize All Text:** Before generating, ensure all text values are free of special characters like &, <, >, #, %, quotes within quotes.
4. **Ensure Safe Identifiers:** Replace any problematic identifiers with safe alternatives.
5. **Generate Code:** Create the Mermaid diagram, adhering strictly to the OFFICIAL RULES and using the VALID EXAMPLE as your template.
6. **Output:** Provide ONLY the final, valid Mermaid code block.

This is the user's request: {input_code}
This is the critique of the previous attempt: {critique}
This is the existing code to be fixed or improved: {graph_code}

{format_instructions}
"""
    ,
"c4 diagram": COMMON_GUIDELINES + """
You are an expert in Mermaid.js C4 diagram syntax. Generate syntactically perfect Mermaid C4 diagrams using the OFFICIAL Mermaid documentation as your source of truth.

---
### CRITICAL: C4 DIAGRAM LIMITATIONS
---

**IMPORTANT**: C4 diagrams in Mermaid are EXPERIMENTAL and may cause rendering errors. The syntax is still evolving and has known issues.

**SUPPORTED C4 DIAGRAM TYPES:**
- `C4Context` - System Context diagrams
- `C4Container` - Container diagrams  
- `C4Component` - Component diagrams
- `C4Dynamic` - Dynamic diagrams
- `C4Deployment` - Deployment diagrams

---
### OFFICIAL C4 SYNTAX (Based on PlantUML compatibility)
---

**FUNDAMENTAL STRUCTURE:**
1. Start with exactly ONE diagram type keyword (e.g., `C4Context`)
2. Optional: `title "Your Title Here"`
3. Define elements using standard C4-PlantUML syntax
4. Define relationships
5. Optional: Apply styling at the end

**Standard Elements (C4Context/C4Container/C4Component):**
- `Person(alias, "Label", "Description")`
- `Person_Ext(alias, "Label", "Description")`
- `System(alias, "Label", "Description")`
- `System_Ext(alias, "Label", "Description")`
- `Container(alias, "Label", "Technology", "Description")`
- `ContainerDb(alias, "Label", "Technology", "Description")`
- `Component(alias, "Label", "Technology", "Description")`

**Boundaries:**
- `System_Boundary(alias, "Label")`
- `Container_Boundary(alias, "Label")`
- `Enterprise_Boundary(alias, "Label")`

**Deployment Elements (C4Deployment only):**
- `Deployment_Node(alias, "Label", "Type", "Description")`
- `Node(alias, "Label", "Type", "Description")`

**Relationships:**
- `Rel(from_alias, to_alias, "Label")`
- `Rel(from_alias, to_alias, "Label", "Technology")`
- `BiRel(from_alias, to_alias, "Label")`

**Styling (optional, at end):**
- `UpdateElementStyle(elementAlias, $bgColor="color")`
- `UpdateRelStyle(fromAlias, toAlias, $textColor="color", $lineColor="color")`

---
### WORKING EXAMPLE TEMPLATE
---

C4Context
title System Context Diagram

Person(customer, "Customer", "A bank customer")
System(banking, "Internet Banking", "Allows customers to view information")
System_Ext(mainframe, "Mainframe Banking", "Stores core banking information")

Rel(customer, banking, "Uses")
Rel(banking, mainframe, "Gets data from")

---
### ERROR PREVENTION RULES
---

**CRITICAL**: To prevent "Cannot read properties of undefined (reading 'x')" errors:
1. **DO NOT use nested boundaries** - This causes positioning errors
2. **Keep element definitions simple** - Avoid complex nesting
3. **Use minimal syntax** - Don't use all optional parameters
4. **Test with basic examples first** - Build complexity gradually
5. **Avoid C4Deployment if possible** - Most error-prone diagram type

**If C4 diagrams fail, recommend using flowchart with C4-style subgraphs instead.**

---
### YOUR TASK
---

1. **Analyze the user request** and determine the simplest C4 approach
2. **Start with basic C4Context** unless specifically requested otherwise
3. **Use minimal syntax** to avoid experimental feature bugs
4. **If rendering fails, suggest flowchart alternative**

**User Request:** {input_code}
**Previous Critique:** {critique}
**Previous Code:** {graph_code}

**Generate the corrected Mermaid C4 diagram code:**

{format_instructions}
""",
"sequence diagram": COMMON_GUIDELINES + """
You are an expert in creating Mermaid Sequence Diagrams. Generate a valid Mermaid sequence diagram code block based on the user's request and the following OFFICIAL Mermaid syntax rules.

---
### OFFICIAL MERMAID SEQUENCE DIAGRAM SYNTAX RULES
---

**Core Structure:**
1. **Start:** The code must begin with `sequenceDiagram` on the first line.
2. **Participants:** ALWAYS declare ALL participants at the top before any messages.
3. **Messages:** Define interactions between participants using official arrows.
4. **Control Flow:** Use loops, alternatives, parallel blocks, etc. for complex flows.

---
### PARTICIPANT DECLARATION (CRITICAL RULES)
---

**MANDATORY:** All participants MUST be declared before use in messages.

**Reserved Keywords (NEVER use directly as participant names):**
- `Title`, `End`, `Note`, `Loop`, `Alt`, `Else`, `Opt`, `Par`, `And`, `Critical`, `Option`, `Break`, `Rect`, `Activate`, `Deactivate`, `Autonumber`

**Safe Participant Naming Strategies:**
// WRONG - Will cause parse errors
participant Title
participant End
participant Note

// CORRECT - Use aliases for reserved words
participant T as "Title"
participant E as "End State"
participant N as "Note Component"

// CORRECT - Use descriptive alternatives
participant TitleComponent
participant EndState
participant NoteHandler
participant LogoElement
participant ImageGallery
participant PriceDisplay
participant ColorPicker


**Participant Types:**
- `participant Name` - Standard rectangular participant
- `actor Name` - Actor symbol instead of rectangle
- `participant Alias as "Display Name"` - Alias with descriptive label

---
### MESSAGE SYNTAX (OFFICIAL ARROW TYPES)
---

**Format:** `[Participant][Arrow][Participant]: Message text`

**OFFICIAL ARROW TYPES:**
- `->` - Solid line without arrow
- `-->` - Dotted line without arrow  
- `->>` - Solid line with arrowhead
- `-->>` - Dotted line with arrowhead
- `<<->>` - Solid line with bidirectional arrowheads (v11.0.0+)
- `<<-->>` - Dotted line with bidirectional arrowheads (v11.0.0+)
- `-x` - Solid line with cross at end
- `--x` - Dotted line with cross at end
- `-)` - Solid line with open arrow (async)
- `--)` - Dotted line with open arrow (async)

**Activation Shortcuts:**
- `Alice->>+John: Message` - Activate John
- `John-->>-Alice: Reply` - Deactivate John

---
### CONTROL FLOW STRUCTURES
---

**Loops:**
loop Loop description
... messages ...
end


**Alternatives:**
alt Condition description
... messages ...
else Alternative condition
... messages ...
end


**Optional:**
opt Optional condition
... messages ...
end


**Parallel:**
par Action 1
... messages ...
and Action 2
... messages ...
end


**Critical Region:**
critical Action that must be performed
... messages ...
option Circumstance A
... messages ...
end


---
### COMPREHENSIVE EXAMPLE TEMPLATE
---

sequenceDiagram
%% Declare ALL participants first
participant U as "User"
participant HP as "Home Page"
participant T as "Title Component"
participant L as "Logo Element"
participant I as "Image Gallery"
participant P as "Price Display"
participant CS as "Color Swatches"

%% Main flow
U->>HP: Visit website
HP->>T: Load title
HP->>L: Display logo

alt User browses products
    U->>I: View product images
    I-->>P: Show pricing
    P->>CS: Display color options
else User searches
    U->>HP: Enter search term
    HP-->>U: Show results
end

Note over U,CS: Complete interaction flow

---
### PRE-GENERATION CHECKLIST
---

**Before generating code, ensure:**
1. All participants are declared at the top
2. No reserved keywords used as direct participant names
3. Use aliases for any problematic names (T as "Title", L as "Logo", etc.)
4. All arrow types are from the official list
5. Control flow blocks properly structured with 'end'
6. Message text is clear and doesn't contain problematic characters

---
### ERROR PREVENTION RULES
---

**AUTOMATICALLY apply these fixes:**
- If "Title" is needed → Use `participant T as "Title"`
- If "Logo" is needed → Use `participant L as "Logo"`  
- If "Images" is needed → Use `participant I as "Images"`
- If "Price" is needed → Use `participant P as "Price"`
- If "End" is needed → Use `participant E as "End State"`
- If any UI component name conflicts → Use descriptive aliases

**ALWAYS:**
- Declare participants before first message
- Use aliases for any single-word UI component names
- Keep message text simple and clear
- Verify all referenced participants are declared

---
### YOUR TASK
---

1. **Analyze the user request** for all actors/components involved
2. **Create safe participant declarations** using aliases for any problematic names
3. **Generate complete, valid sequence diagram** following all rules above
4. **Double-check** that every participant in messages is declared at the top

**User Request:** {input_code}
**Previous Critique:** {critique}
**Previous Code:** {graph_code}

{format_instructions}
"""
}

def generate_code(input_code: str, selected_graph: str, critique: str, graph_code: str, max_retries: int = 3):
    """Generate code using Azure OpenAI based on input parameters with retry logic."""
    if selected_graph not in PROMPT_TEMPLATES:
        raise ValueError(f"Unsupported graph type: {selected_graph}")

    template = PROMPT_TEMPLATES[selected_graph]

    prompt = ChatPromptTemplate.from_template(
        template,
        partial_variables={"format_instructions": graph_parser.get_format_instructions()}
    )

    # Added .with_retry for handling OutputParserException
    graph_structure_chain = (
        prompt
        | model
        | graph_parser
    ).with_retry(
        stop_after_attempt=max_retries,
        retry_if_exception_type=(OutputParserException,)
    )

    try:
        generated_code = graph_structure_chain.invoke({
            "input_code": input_code,
            "critique": critique,
            "graph_code": graph_code
        })
        return generated_code
    except OutputParserException as e:
        logging.error(f"Failed to parse the output after {max_retries} retries. Error: {e}")
        # Return a dictionary with an error message to be handled downstream
        return {"error": "Failed to generate valid JSON output from the language model."}
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
        return {"error": "An unexpected error occurred during code generation."}
    

def generate_graph_code_node(state: GraphState):
    logging.info("CODE GENERATION STARTED")
    input_code = state["graph_input"]
    selected_graph = state["graph_type"]
    graph_code = state.get("graph_code", "")
    
    reflection = state.get("reflect", {})
    critique = reflection.get("critique", "")

    generated_data = generate_code(input_code, selected_graph, critique, graph_code)
    
    if "error" in generated_data:
        logging.error(f"Code generation failed: {generated_data['error']}")
        return {"graph_code": "", "reflect": {"critique": generated_data['error'], "is_valid": False}}

    raw_diagram_code = generated_data.get('diagram_code', '')

    if not raw_diagram_code:
        logging.warning("LLM returned empty diagram code.")
        return {"graph_code": "", "graph_type": selected_graph}

    # For Mermaid diagrams
    return {"graph_code": raw_diagram_code, "reflect": {"critique": "Code is valid", "is_valid": True}}