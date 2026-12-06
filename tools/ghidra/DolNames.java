// Pre-analysis: disassemble + create a function at every guest symbol (guest_symbols.tsv), with its name.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.symbol.SourceType;
import java.nio.file.*;
import java.util.*;

public class DolNames extends GhidraScript {
    @Override
    public void run() throws Exception {
        List<String> lines = Files.readAllLines(Paths.get(getScriptArgs()[0]));
        int made = 0, named = 0;
        for (String l : lines.subList(1, lines.size())) {
            String[] c = l.split("\t", -1);
            Address a = toAddr(Long.parseLong(c[0], 16));
            if (currentProgram.getMemory().getBlock(a) == null || !currentProgram.getMemory().getBlock(a).isExecute()) continue;
            String nm = c[3].replaceAll(" [(]used by .*[)]$", "").replaceAll("[^A-Za-z0-9_:~]", "_").replace("::", "__");
            if (!nm.matches(".*_8[0-9A-F]{7}$")) nm = nm + "_" + c[0].toUpperCase();
            disassemble(a);
            Function f = getFunctionAt(a);
            if (f == null) { f = createFunction(a, nm); if (f != null) made++; }
            if (f != null) { f.setName(nm, SourceType.USER_DEFINED); named++; }
        }
        println("functions created " + made + ", named " + named);
    }
}
