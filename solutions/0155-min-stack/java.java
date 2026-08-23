class MinStack {
    Stack<Integer> stack;
    Stack<Integer> Minstack;

    public MinStack() {
       Minstack=new Stack<>();
        stack=new Stack<>(); 
    }
    
    public void push(int value) {
        stack.push(value);
        if(Minstack.isEmpty()||Minstack.peek()>=value){
            Minstack.push(value);
        }
    }
    
    public void pop() {
       int top= stack.pop();
       if(top==Minstack.peek())
       Minstack.pop();

      
    }
    
    public int top() {
        return stack.peek();
    }
    
    public int getMin() {
        return Minstack.peek();
    }
}

/**
 * Your MinStack object will be instantiated and called as such:
 * MinStack obj = new MinStack();
 * obj.push(value);
 * obj.pop();
 * int param_3 = obj.top();
 * int param_4 = obj.getMin();
 */
