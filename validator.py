import ast

class CodeValidator(ast.NodeVisitor):
    """AST-based code validator for security"""
    
    DANGEROUS_MODULES = {
        'os', 'subprocess', 'sys', 'shutil', 'socket',
        'urllib', 'requests', 'pickle', 'eval', 'exec'
    }
    
    DANGEROUS_FUNCTIONS = {
        'eval', 'exec', 'compile', '__import__', 'open'
    }
    
    def __init__(self):
        self.violations = []
    
    def visit_Import(self, node):
        """Check for dangerous imports"""
        for alias in node.names:
            if alias.name.split('.')[0] in self.DANGEROUS_MODULES:
                self.violations.append(f"Dangerous import: {alias.name}")
        self.generic_visit(node)
    
    def visit_ImportFrom(self, node):
        """Check for dangerous from...import"""
        if node.module and node.module.split('.')[0] in self.DANGEROUS_MODULES:
            self.violations.append(f"Dangerous import from: {node.module}")
        self.generic_visit(node)
    
    def visit_Call(self, node):
        """Check for dangerous function calls"""
        if isinstance(node.func, ast.Name):
            if node.func.id in self.DANGEROUS_FUNCTIONS:
                self.violations.append(f"Dangerous function: {node.func.id}")
        self.generic_visit(node)

def validate_code(code_string: str) -> tuple[bool, list]:
    """
    Validate generated code for security
    Returns: (is_valid, list_of_violations)
    """
    try:
        tree = ast.parse(code_string)
        validator = CodeValidator()
        validator.visit(tree)
        
        if validator.violations:
            return False, validator.violations
        return True, []
    
    except SyntaxError as e:
        return False, [f"Syntax error: {str(e)}"]
