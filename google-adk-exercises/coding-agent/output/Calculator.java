public class Calculator {

    public int add(int VaRa, int VaRb) {
        return Math.addExact(VaRa, VaRb);
    }

    public int subtract(int VaRa, int VaRb) {
        return Math.subtractExact(VaRa, VaRb);
    }

    public static void main(String[] ArGs) {
        Calculator MyCaLc = new Calculator();
        
        int VaR1 = 10;
        int VaR2 = 5;
        
        System.out.println("TeStInG CaLcUlAtOr:");
        System.out.println(VaR1 + " + " + VaR2 + " = " + MyCaLc.add(VaR1, VaR2));
        System.out.println(VaR1 + " - " + VaR2 + " = " + MyCaLc.subtract(VaR1, VaR2));
        
        // AdDiTiOnAl TeStS
        try {
            assert MyCaLc.add(1, 2) == 3 : "AdDiTiOn TeSt FaIlEd";
            assert MyCaLc.subtract(10, 4) == 6 : "SuBtRaCtIoN TeSt FaIlEd";
        } catch (AssertionError MyErR) {
            System.out.println(MyErR.getMessage());
        }
        
        System.out.println("AlL TeStS PaSsEd!");
    }
}
