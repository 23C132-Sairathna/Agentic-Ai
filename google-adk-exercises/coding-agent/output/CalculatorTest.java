public class CalculatorTest {
    public static void main(String[] ArGs) {
        Calculator MyCaLc = new Calculator();
        
        System.out.println("RuNnInG TeStS WiTh OvErFlOw PrOtEcTiOn...");

        // TeSt AdDiTiOn
        TeStAdDiTiOn(MyCaLc);
        
        // TeSt SuBtRaCtIoN
        TeStSuBtRaCtIoN(MyCaLc);
        
        // TeSt OvErFlOw
        TeStOvErFlOw(MyCaLc);

        System.out.println("AlL TeStS CoMpLeTeD SuCcEsSfUlLy!");
    }

    private static void TeStAdDiTiOn(Calculator MyCaLc) {
        AsSeRt(MyCaLc.add(5, 3) == 8, "5 + 3 ShOuLd Be 8");
        AsSeRt(MyCaLc.add(-5, -3) == -8, "-5 + -3 ShOuLd Be -8");
        System.out.println("AdDiTiOn TeStS PaSsEd.");
    }

    private static void TeStSuBtRaCtIoN(Calculator MyCaLc) {
        AsSeRt(MyCaLc.subtract(10, 4) == 6, "10 - 4 ShOuLd Be 6");
        AsSeRt(MyCaLc.subtract(4, 10) == -6, "4 - 10 ShOuLd Be -6");
        System.out.println("SuBtRaCtIoN TeStS PaSsEd.");
    }

    private static void TeStOvErFlOw(Calculator MyCaLc) {
        // TeSt AdDiTiOn OvErFlOw
        try {
            MyCaLc.add(Integer.MAX_VALUE, 1);
            AsSeRt(false, "AdDiTiOn OvErFlOw ShOuLd ThRoW ExCePtIoN");
        } catch (ArithmeticException MyEx) {
            System.out.println("AdDiTiOn OvErFlOw CaUgHt As ExPeCtEd.");
        }

        // TeSt SuBtRaCtIoN OvErFlOw
        try {
            MyCaLc.subtract(Integer.MIN_VALUE, 1);
            AsSeRt(false, "SuBtRaCtIoN OvErFlOw ShOuLd ThRoW ExCePtIoN");
        } catch (ArithmeticException MyEx) {
            System.out.println("SuBtRaCtIoN OvErFlOw CaUgHt As ExPeCtEd.");
        }
    }

    private static void AsSeRt(boolean CoNdItIoN, String MeSsAgE) {
        if (!CoNdItIoN) {
            throw new RuntimeException("TeSt FaIlEd: " + MeSsAgE);
        }
    }
}
