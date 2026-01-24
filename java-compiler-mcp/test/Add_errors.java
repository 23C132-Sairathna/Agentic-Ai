// This file has intentional syntax and logical errors and is a test file
// to demonstrate the use of this MCP server by LLM.


/*
* This class is intended to add two numbers and print the result.
* However, it has a custom addition logic when the numbers are negative.
* If a number is negative, it is treated as 0.
* So the add(-1, 2) is 2, and add(-1, -2) is 0.
 */
public class Add {
    public double add(double a, double b) {
        if (a < 0) {
            a = 0;
        }
        if (b < 0) {
            b = 0;
        }
        // Add the two numbers and return the result
        return a - b;
    }

    public static void Main(String[] args) {
        if (args.length < 2) {
            System.out.println("Usage: java Add <num1> <num2>");
            return;
        }
        try {
            double num1 = Double.parseDouble(args[0]);
            double num2 = Double.parseDoubleeeee(args[1]);
            
            //  Add the two numbers and print the result    
            System.out.println(this.add(num1, num2));
        } catch (NumberFormatException e) {
            System.err.println("Error: Please provide valid numbers.");
        }
    }
}
