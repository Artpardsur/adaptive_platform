import streamlit as st
import json
import os
from core.generator import TaskGenerator, TemplateCreator
from core.adapter import SimpleAdaptiveEngine
from core.expression_evaluator import ExpressionEvaluator

# Page configuration
st.set_page_config(
    page_title="Universal Adaptive Learning Platform",
    page_icon="🧮",
    layout="wide"
)

# Initialize session state
if 'generator' not in st.session_state:
    st.session_state.generator = TaskGenerator()
    # Load templates if file exists
    if os.path.exists('templates/math_templates.json'):
        st.session_state.generator.load_templates('templates/math_templates.json')

if 'adapter' not in st.session_state:
    st.session_state.adapter = SimpleAdaptiveEngine()

if 'current_user' not in st.session_state:
    st.session_state.current_user = None

if 'current_task' not in st.session_state:
    st.session_state.current_task = None

if 'evaluator' not in st.session_state:
    st.session_state.evaluator = ExpressionEvaluator()

# Title
st.title("🧮 Universal Adaptive Learning Platform")
st.markdown("---")

# Sidebar with user info
with st.sidebar:
    st.header("👤 User")
    
    # Simple "login" without passwords for demo
    user_name = st.text_input("Your name", value=st.session_state.current_user or "")
    if st.button("Login/Change user"):
        st.session_state.current_user = user_name
        st.rerun()
    
    if st.session_state.current_user:
        st.success(f"Logged in as: {st.session_state.current_user}")
        
        if st.button("Logout"):
            st.session_state.current_user = None
            st.rerun()
    
    st.markdown("---")
    
    # Navigation
    mode = st.radio(
        "Mode:",
        ["📝 Solve tasks", "🔧 Create template", "📊 Statistics"]
    )

# Main content
if not st.session_state.current_user:
    st.info("👆 Please enter your name in the sidebar to start")
    st.stop()

# Solve tasks mode
if mode == "📝 Solve tasks":
    st.header("📝 Solve Tasks")
    
    # Topic selection
    if st.session_state.generator.templates:
        template_names = [f"{t['name']} ({t['subject']})" for t in st.session_state.generator.templates]
        selected = st.selectbox("Select topic:", template_names)
        idx = template_names.index(selected)
        template = st.session_state.generator.templates[idx]
        
        st.session_state.generator.select_template(template['id'])
        
        # Display topic info
        with st.expander("ℹ️ About topic"):
            st.write(template.get('description', 'No description'))
            st.write("**Variables:**")
            for var, info in template['variables'].items():
                st.write(f"- {var}: from {info['min']} to {info['max']}")
        
        # Generate task
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🎲 New task", type="primary", use_container_width=True):
                # Get recommended difficulty
                difficulty = st.session_state.adapter.get_difficulty_for_user(
                    st.session_state.current_user, template['id']
                )
                
                # Generate task
                task_text, variables, answer = st.session_state.generator.generate_variant(
                    difficulty=difficulty
                )
                
                st.session_state.current_task = {
                    'text': task_text,
                    'variables': variables,
                    'answer': answer,
                    'template_id': template['id'],
                    'difficulty': difficulty
                }
        
        with col2:
            if st.button("ℹ️ Show solution", use_container_width=True):
                if st.session_state.current_task:
                    steps = st.session_state.generator.get_solution_steps(
                        st.session_state.current_task['variables']
                    )
                    st.session_state.show_solution = steps
        
        # Display current task
        if st.session_state.current_task:
            st.markdown("---")
            st.subheader("📌 Task:")
            st.info(st.session_state.current_task['text'])
            
            # Show difficulty level
            diff = st.session_state.current_task['difficulty']
            if diff == 'easy':
                st.caption("🟢 Easy level")
            elif diff == 'medium':
                st.caption("🟡 Medium level")
            else:
                st.caption("🔴 Hard level")
            
            # Answer input
            user_answer = st.text_input("✏️ Your answer:", placeholder="Enter answer")
            
            if st.button("✅ Check", use_container_width=True):
                if user_answer:
                    correct = st.session_state.current_task['answer']
                    
                    # Simple comparison (for numbers)
                    try:
                        # Try to convert user answer to number
                        user_num = float(user_answer)
                        
                        # Check if correct answer is a number
                        if isinstance(correct, (int, float)):
                            is_correct = abs(user_num - correct) < 0.01
                        else:
                            is_correct = False
                            
                    except ValueError:
                        # If not a number, compare as strings
                        is_correct = user_answer.lower().strip() == str(correct).lower().strip()
                    
                    # Record attempt
                    st.session_state.adapter.record_attempt(
                        st.session_state.current_user,
                        st.session_state.current_task['template_id'],
                        st.session_state.current_task['variables'],
                        is_correct
                    )
                    
                    if is_correct:
                        st.success(f"✅ Correct! Answer: {correct}")
                    else:
                        st.error(f"❌ Incorrect. Correct answer: {correct}")
                    
                    # Show topic statistics
                    stats = st.session_state.adapter.get_statistics(st.session_state.current_user)
                    if template['id'] in stats['topics']:
                        t = stats['topics'][template['id']]
                        st.caption(f"This topic: solved {t['total']}, correct {t['correct']} "
                                 f"({t['correct']/t['total']*100:.0f}%)")
            
            # Display solution
            if hasattr(st.session_state, 'show_solution'):
                st.markdown("---")
                st.subheader("📖 Solution:")
                for step in st.session_state.show_solution:
                    # Try to substitute values into steps
                    try:
                        step_with_values = step.format(**st.session_state.current_task['variables'])
                        st.write(step_with_values)
                    except:
                        st.write(step)
    else:
        st.warning("No task templates loaded. Switch to Create template mode or add templates/math_templates.json file")

# Create template mode
elif mode == "🔧 Create template":
    st.header("🔧 Create New Task Template")
    
    with st.form("template_form"):
        st.subheader("Basic Information")
        
        col1, col2 = st.columns(2)
        with col1:
            template_id = st.text_input("Template ID*", 
                                       placeholder="e.g., quadratic_eq",
                                       help="Unique identifier, use only letters and _")
            name = st.text_input("Name*", placeholder="Quadratic Equations")
            subject = st.selectbox("Subject*", ["math", "physics", "chemistry", "biology"])
        
        with col2:
            topic = st.text_input("Topic*", placeholder="algebra")
            description = st.text_area("Description", height=100)
        
        st.markdown("---")
        st.subheader("Task Text (multiple variations allowed)")
        st.caption("Use {variables} in curly braces")
        
        text_vars = []
        for i in range(3):
            text = st.text_input(f"Variation {i+1}", 
                               key=f"text_{i}",
                               placeholder="Example: Solve equation {a}x + {b} = 0")
            if text:
                text_vars.append(text)
        
        st.markdown("---")
        st.subheader("Variables")
        st.caption("Set ranges for variables")
        
        num_vars = st.number_input("Number of variables", min_value=1, max_value=5, value=2)
        
        variables = {}
        for i in range(int(num_vars)):
            st.write(f"**Variable {i+1}**")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                var_name = st.text_input(f"Name", key=f"var_name_{i}", placeholder="x")
            with col2:
                var_type = st.selectbox(f"Type", ["float", "int"], key=f"var_type_{i}")
            with col3:
                min_val = st.number_input(f"Min", value=-10.0, key=f"var_min_{i}")
            with col4:
                max_val = st.number_input(f"Max", value=10.0, key=f"var_max_{i}")
            
            if var_name:
                variables[var_name] = {
                    "type": var_type,
                    "min": float(min_val),
                    "max": float(max_val),
                    "step": 1.0 if var_type == "int" else 0.1
                }
        
        st.markdown("---")
        st.subheader("Formula for Answer Calculation")
        st.caption("""
        You can use:
        - Arithmetic operations: +, -, *, /, ** (power)
        - Functions: sqrt(), sin(), cos(), log(), exp()
        - Constants: pi, e
        - Conditional expressions: if condition: value | else: value
        Example: if D > 0: (-b + sqrt(D))/(2*a) | else: 'no real roots'
        """)
        
        formula = st.text_area("Formula*", height=100,
                              placeholder="Example: -b/a or if a!=0: -b/a | else: 'no solution'")
        
        st.markdown("---")
        st.subheader("Solution Steps (optional)")
        
        solution_steps = []
        for i in range(4):
            step = st.text_input(f"Step {i+1}", key=f"step_{i}",
                               placeholder="Example: Move {b} to the right side")
            if step:
                solution_steps.append(step)
        
        st.markdown("---")
        st.subheader("Difficulty Levels")
        st.caption("Set ranges for each level (leave empty for auto-adjustment)")
        
        use_difficulty = st.checkbox("Configure difficulty levels manually")
        
        difficulty_levels = {}
        if use_difficulty:
            tabs = st.tabs(["Easy", "Medium", "Hard"])
            
            for tab, level in zip(tabs, ["easy", "medium", "hard"]):
                with tab:
                    level_ranges = {}
                    for var_name in variables.keys():
                        col1, col2 = st.columns(2)
                        with col1:
                            min_val = st.number_input(f"{var_name} min", 
                                                     value=variables[var_name]['min'],
                                                     key=f"{level}_{var_name}_min")
                        with col2:
                            max_val = st.number_input(f"{var_name} max",
                                                     value=variables[var_name]['max'],
                                                     key=f"{level}_{var_name}_max")
                        level_ranges[var_name] = [min_val, max_val]
                    difficulty_levels[level] = level_ranges
        
        submitted = st.form_submit_button("💾 Save Template", type="primary")
        
        if submitted:
            if not template_id or not name or not text_vars or not variables or not formula:
                st.error("Please fill all required fields")
            else:
                # Create template
                template = {
                    "id": template_id,
                    "name": name,
                    "subject": subject,
                    "topic": topic or name,
                    "description": description,
                    "text_variations": text_vars,
                    "variables": variables,
                    "formula": formula,
                    "solution_template": solution_steps
                }
                
                # Add difficulty levels if configured
                if use_difficulty and difficulty_levels:
                    template["difficulty_levels"] = difficulty_levels
                
                # Test the formula
                try:
                    # Create test values
                    test_vars = {}
                    for var_name, var_info in variables.items():
                        test_vars[var_name] = var_info['min']
                    
                    # Try to evaluate
                    result = st.session_state.evaluator.evaluate(formula, test_vars)
                    
                    # Add to generator
                    st.session_state.generator.add_template(template)
                    
                    # Save to file
                    try:
                        # Load existing templates
                        if os.path.exists('templates/math_templates.json'):
                            with open('templates/math_templates.json', 'r', encoding='utf-8') as f:
                                data = json.load(f)
                        else:
                            data = {"templates": []}
                        
                        # Add new template
                        data["templates"].append(template)
                        
                        # Save
                        with open('templates/math_templates.json', 'w', encoding='utf-8') as f:
                            json.dump(data, f, ensure_ascii=False, indent=2)
                        
                        st.success("✅ Template successfully created and saved!")
                        st.json(template)
                        
                    except Exception as e:
                        st.warning(f"Template created but not saved to file: {e}")
                        st.json(template)
                        
                except Exception as e:
                    st.error(f"Error in formula: {e}")

# Statistics mode
elif mode == "📊 Statistics":
    st.header("📊 My Statistics")
    
    stats = st.session_state.adapter.get_statistics(st.session_state.current_user)
    
    if stats['total'] == 0:
        st.info("No solved tasks yet. Start solving!")
    else:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total tasks", stats['total'])
        with col2:
            st.metric("Correct", stats['correct'])
        with col3:
            st.metric("Success rate", f"{stats['accuracy']*100:.1f}%")
        
        st.markdown("---")
        st.subheader("Statistics by Topic")
        
        for topic_id, topic_stats in stats['topics'].items():
            # Find topic name
            topic_name = topic_id
            for t in st.session_state.generator.templates:
                if t['id'] == topic_id:
                    topic_name = t['name']
                    break
            
            accuracy = topic_stats['correct'] / topic_stats['total'] if topic_stats['total'] > 0 else 0
            
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"**{topic_name}**")
            with col2:
                st.write(f"{topic_stats['correct']}/{topic_stats['total']}")
            with col3:
                st.write(f"{accuracy*100:.0f}%")
            
            # Progress bar
            st.progress(accuracy)

# Footer
st.markdown("---")
st.caption("""
**Universal Adaptive Learning Platform**  
Teacher enters formula once → platform generates unlimited unique tasks  
Formulas are entered as text, supports any mathematical expressions
""")