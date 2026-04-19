"""
Dynamic Task Generator module for the execution package.

This module handles the generation of tasks based on previous results.
It supports iteration over collections of results and conditional task generation.
"""

import logging
import uuid
from typing import Any

from ..msg import MessageStore
from .reference_resolver import ReferenceResolver

logger = logging.getLogger(__name__)

class DynamicTaskGenerator:
    """
    Generates tasks dynamically based on previous results.
    
    This class provides methods for generating tasks based on previous results,
    including support for iteration over collections of results and conditional
    task generation.
    """
    
    def __init__(self, store: MessageStore, action_map: dict[str, dict[str, Any]]):
        """
        Initialize the dynamic task generator.
        
        Args:
            store: Message store that holds task outputs
            action_map: Mapping from task IDs to actions and parameters
        """
        self.store = store
        self.action_map = action_map
        self.task_templates = {}  # Store task templates
        self.generated_tasks = {}  # Store generated tasks
        
    def register_template(self, template_id: str, template: dict[str, Any]):
        """
        Register a task template.
        
        Args:
            template_id: ID of the template
            template: Template definition
        """
        self.task_templates[template_id] = template
        logger.info(f"Registered task template: {template_id}")
        
    def generate_tasks_from_template(self, template_id: str, context: dict[str, Any] = None) -> list[str]:
        """
        Generate tasks from a template.
        
        Args:
            template_id: ID of the template to use
            context: Context for template instantiation (optional)
            
        Returns:
            List of generated task IDs
        """
        if template_id not in self.task_templates:
            logger.error(f"Template not found: {template_id}")
            return []
            
        template = self.task_templates[template_id]
        template_type = template.get("type", "simple")
        
        if template_type == "for_each":
            return self._generate_for_each_tasks(template, context)
        elif template_type == "conditional":
            return self._generate_conditional_tasks(template, context)
        else:
            return self._generate_simple_tasks(template, context)
            
    def _generate_simple_tasks(self, template: dict[str, Any], context: dict[str, Any] = None) -> list[str]:
        """
        Generate a single task from a template.
        
        Args:
            template: Template definition
            context: Context for template instantiation (optional)
            
        Returns:
            List containing the generated task ID
        """
        # Generate a unique task ID
        task_id = self._generate_task_id(template.get("id_prefix", "t"))
        
        resolver = ReferenceResolver(self.store, context=context)
        
        # Create the task from the template
        task = {
            "action": template.get("action"),
            "parameters": resolver.resolve(template.get("parameters", {})),
            "name": resolver.resolve(template.get("name", f"Task {task_id}"))
        }
        
        # Add the task to the action map
        self.action_map[task_id] = task
        
        # Add to generated tasks
        self.generated_tasks[task_id] = {
            "template_id": template.get("id"),
            "context": context
        }
        
        logger.info(f"Generated task {task_id} from template")
        
        return [task_id]
        
    def _generate_for_each_tasks(self, template: dict[str, Any], context: dict[str, Any] = None) -> list[str]:
        """
        Generate tasks for each item in a collection.
        
        Args:
            template: Template definition
            context: Context for template instantiation (optional)
            
        Returns:
            List of generated task IDs
        """
        # Get the collection to iterate over
        collection_ref = template.get("collection")
        if not collection_ref:
            logger.error("No collection specified for for_each template")
            return []
            
        # Resolve the collection reference
        resolver = ReferenceResolver(self.store, context=context)
        collection = resolver.resolve(collection_ref)

        if not collection or not isinstance(collection, (list, dict)):
            logger.error(f"Invalid collection for for_each template: {collection}")
            return []
            
        # Convert dict to list of (key, value) tuples if necessary
        items = collection.items() if isinstance(collection, dict) else enumerate(collection)
        
        # Generate a task for each item
        generated_task_ids = []
        
        for idx, item in items:
            # Create item context
            item_context = context.copy() if context else {}
            item_context["item"] = item
            item_context["index"] = idx
            
            item_resolver = ReferenceResolver(self.store, context=item_context)

            # Generate a unique task ID with index
            id_prefix = template.get("id_prefix", "t")
            task_id = self._generate_task_id(f"{id_prefix}_{idx}")
            
            # Create the task from the template
            task = {
                "action": template.get("action"),
                "parameters": item_resolver.resolve(template.get("parameters", {})),
                "name": item_resolver.resolve(template.get("name", f"Task {task_id}"))
            }
            
            # Add the task to the action map
            self.action_map[task_id] = task
            
            # Add to generated tasks
            self.generated_tasks[task_id] = {
                "template_id": template.get("id"),
                "context": item_context
            }
            
            generated_task_ids.append(task_id)
            
        logger.info(f"Generated {len(generated_task_ids)} tasks from for_each template")
        
        return generated_task_ids
        
    def _generate_conditional_tasks(self, template: dict[str, Any], context: dict[str, Any] = None) -> list[str]:
        """
        Generate tasks conditionally based on a condition.
        
        Args:
            template: Template definition
            context: Context for template instantiation (optional)
            
        Returns:
            List of generated task IDs
        """
        # Get the condition
        condition_ref = template.get("condition")
        if not condition_ref:
            logger.error("No condition specified for conditional template")
            return []
            
        # Resolve the condition reference
        resolver = ReferenceResolver(self.store, context=context)
        condition_value = resolver.resolve(condition_ref)
        
        # Check if the condition is truthy
        if condition_value:
            # Use the "then" template
            then_template = template.get("then")
            if not then_template:
                logger.error("No 'then' template specified for conditional template")
                return []
                
            # Generate tasks from the "then" template
            return self._generate_simple_tasks(then_template, context)
        else:
            # Use the "else" template if provided
            else_template = template.get("else")
            if not else_template:
                logger.info("No 'else' template specified for conditional template, skipping")
                return []
                
            # Generate tasks from the "else" template
            return self._generate_simple_tasks(else_template, context)
            
    def _generate_task_id(self, prefix: str = "t") -> str:
        """
        Generate a unique task ID.
        
        Args:
            prefix: Prefix for the task ID
            
        Returns:
            Unique task ID
        """
        # Generate a unique ID using UUID
        unique_id = uuid.uuid4().hex[:6]
        
        # Create the task ID
        task_id = f"{prefix}_{unique_id}"
        
        # Ensure it doesn't conflict with existing task IDs
        while task_id in self.action_map:
            unique_id = uuid.uuid4().hex[:6]
            task_id = f"{prefix}_{unique_id}"
            
        return task_id
