import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import edu.stanford.nlp.ling.*;
import edu.stanford.nlp.process.*;
import edu.stanford.nlp.parser.lexparser.*;
import edu.stanford.nlp.trees.*;

public class GrammarBridge {
 static Map<String,Object> map(Object... a) {Map<String,Object> m=new LinkedHashMap<>();for(int i=0;i<a.length;i+=2)m.put((String)a[i],a[i+1]);return m;}
 static String json(Object x) {
  if(x==null)return "null";if(x instanceof Number||x instanceof Boolean)return x.toString();
  if(x instanceof Map){List<String> out=new ArrayList<>();for(Object e:((Map<?,?>)x).entrySet()){Map.Entry<?,?> p=(Map.Entry<?,?>)e;out.add(json(p.getKey())+":"+json(p.getValue()));}return "{"+String.join(",",out)+"}";}
  if(x instanceof Iterable){List<String> out=new ArrayList<>();for(Object y:(Iterable<?>)x)out.add(json(y));return "["+String.join(",",out)+"]";}
  String s=x.toString();StringBuilder b=new StringBuilder("\"");for(char c:s.toCharArray()){switch(c){case '"':b.append("\\\"");break;case '\\':b.append("\\\\");break;case '\n':b.append("\\n");break;case '\r':b.append("\\r");break;case '\t':b.append("\\t");break;default:if(c<32)b.append(String.format("\\u%04x",(int)c));else b.append(c);}}return b.append('"').toString();
 }
 static int cursor;
 static int nodes(Tree t,List<Map<String,Object>> rows){int id=rows.size(),begin=cursor;Map<String,Object> m=map("id",id,"label",t.value());rows.add(m);List<Integer> children=new ArrayList<>();if(t.isLeaf())cursor++;else for(Tree c:t.children())children.add(nodes(c,rows));m.put("begin_token",begin);m.put("end_token",cursor);m.put("children",children);return id;}
 public static void main(String[] args)throws Exception{
  LexicalizedParser lp=LexicalizedParser.loadModel(args[0],"-PCFG","-maxLength","200","-retainTmpSubcategories");
  if(!lp.getOp().doPCFG||lp.getOp().doDep||lp.reranker!=null)throw new IllegalStateException("Not a pure PCFG configuration");
  System.err.println("JAVA="+System.getProperty("java.runtime.version")+" MAX_HEAP="+Runtime.getRuntime().maxMemory());
  System.err.println("VERIFIED_PCFG_ONLY doPCFG="+lp.getOp().doPCFG+" doDep="+lp.getOp().doDep+" reranker="+lp.reranker+" class="+lp.getClass().getName());
  TreebankLanguagePack tlp=new PennTreebankLanguagePack();tlp.setGenerateOriginalDependencies(true);GrammaticalStructureFactory gsf=tlp.grammaticalStructureFactory();
  try(BufferedReader in=Files.newBufferedReader(Paths.get(args[1]),StandardCharsets.UTF_8);PrintWriter out=new PrintWriter(Files.newBufferedWriter(Paths.get(args[2]),StandardCharsets.UTF_8))){String line;
   while((line=in.readLine())!=null){String[] parts=line.split("\t",3);String kind=parts[0],id=parts[1],text=new String(Base64.getDecoder().decode(parts[2]),StandardCharsets.UTF_8);long start=System.nanoTime();Map<String,Object> result=map("id",id,"kind",kind,"text",text);
    try{
     List<CoreLabel> tok=new PTBTokenizer<CoreLabel>(new StringReader(text),new CoreLabelTokenFactory(),"invertible=true,ptb3Escaping=false,tokenizeNLs=false").tokenize();List<TaggedWord> tags=null;Tree tree=null;
     if(kind.equals("S")){tree=lp.apply(tok);tags=tree.taggedYield();if(tags.size()!=tok.size())throw new IllegalStateException("Token/tree yield length mismatch");result.put("tree",tree.toString());List<Map<String,Object>> ns=new ArrayList<>();cursor=0;nodes(tree,ns);result.put("constituents",ns);
      GrammaticalStructure gs=gsf.newGrammaticalStructure(tree);List<Map<String,Object>> deps=new ArrayList<>();for(TypedDependency d:gs.typedDependencies(GrammaticalStructure.Extras.NONE))deps.add(map("relation",d.reln().toString(),"governor",d.gov().index(),"dependent",d.dep().index()));result.put("dependencies",deps);result.put("dependency_scheme","original Stanford Dependencies basic Extras.NONE");
     }
     List<Map<String,Object>> tokens=new ArrayList<>();for(int i=0;i<tok.size();i++){CoreLabel t=tok.get(i);String tag=tags==null?null:tags.get(i).tag();tokens.add(map("index",i+1,"word",t.word(),"original",t.originalText(),"begin_utf16",t.beginPosition(),"end_utf16",t.endPosition(),"pos",tag,"lemma",tag==null?null:Morphology.lemmaStatic(t.word(),tag)));}result.put("tokens",tokens);result.put("error",null);
    }catch(Exception e){result.put("error",e.toString());e.printStackTrace(System.err);}
    result.put("wall_seconds",(System.nanoTime()-start)/1e9);result.put("heap_used_after_bytes",Runtime.getRuntime().totalMemory()-Runtime.getRuntime().freeMemory());out.println(json(result));out.flush();
   }
  }
 }
}
