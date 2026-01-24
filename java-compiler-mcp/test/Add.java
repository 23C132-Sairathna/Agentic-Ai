// This file has intentional syntax and logical errors and is a test file
// to demonstrate the use of this MCP server by LLM.
public class Add {
    public static void Main(String[] args) {
        if (args.length < 2) {
            System.out.println("Usage: java Add <num1> <num2>");
            return;
        }
        try {
            double num1 = Double.parseDouble(args[0]);
            double num2 = Double.parseDoubleeeee(args[1]);
            
            //  Add the two numbers and print the result    
            System.out.println(num1 - num2);
        } catch (NumberFormatException e) {
            System.err.println("Error: Please provide valid numbers.");
        }
    }
}
