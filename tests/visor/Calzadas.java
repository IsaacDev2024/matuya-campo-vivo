import com.google.gson.Gson;
import java.io.InputStreamReader;
import java.util.ArrayList;

/** Centros de los segmentos horizontales, verticales y cruces de la red real. */
final class Calzadas {
    double[][] walls,barriers;
    double half;
    boolean modal;

    ArrayList<double[]> segments(){
        var lanes=new Rescue(new Paths(walls,half,modal),barriers).lanes;
        int n=Paths.N;
        var cells=new ArrayList<double[]>();
        for(int c=lanes.nextSetBit(0);c>=0;c=lanes.nextSetBit(c+1)){
            double x=Paths.x(c),y=Paths.y(c);
            if(lanes.get(c+1))cells.add(new double[]{x,y,0});
            if(lanes.get(c+n))cells.add(new double[]{x,y,1});
            if((lanes.get(c+n)||lanes.get(c-n))&&(lanes.get(c-1)||lanes.get(c+1)))
                cells.add(new double[]{x,y,2});
        }
        return cells;
    }

    public static void main(String[] args){
        Gson gson=new Gson();
        var plans=gson.fromJson(new InputStreamReader(System.in),Calzadas[].class);
        var result=new ArrayList<ArrayList<double[]>>();
        for(var plan:plans)result.add(plan.segments());
        System.out.println(gson.toJson(result));
    }
}
