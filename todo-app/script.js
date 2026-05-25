const todoList = document.querySelector('.todo-list');
const newTodoInput = document.getElementById('newTodo');
const addButton = document.querySelector('.btn-primary');

let todos = [];
let nextId = 1;

function renderTodos() {
  todoList.innerHTML = '';
  todos.forEach((todo, index) => {
    const listItem = document.createElement('li');
    listItem.innerHTML = ` 
      <div class="todo-item">
        <input type="checkbox" id="task-${index}">
        <span>${todo}</span>
        <button class="btn btn-danger">Delete</button>
      </div> 
    `;
    todoList.appendChild(listItem);
  });
}

function addTodo() {
  const todoText = newTodoInput.value;
  if (todoText) {
    todos.push(todoText);
    newTodoInput.value = '';
    renderTodos();
  }
}

function deleteTodo(index) {
  todos.splice(index, 1);
  renderTodos();
}

addButton.addEventListener('click', addTodo);

todoList.addEventListener('click', (event) => {
  if (event.target.type === 'checkbox'){
    const checkbox = event.target;
    const index = parseInt(checkbox.id.split('-')[1]);
    deleteTodo(index);
  }
});

renderTodos();