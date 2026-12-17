import java.util.SplittableRandom;

/** Deliberación pura invocada por la guardia React del residente. */
final class Ebdi {
    static final class Option {
        String id, action, family, metric;
        Double alignment, priorBase, target, prob, benefit, cost, risk, social, observed;
        Integer workHome;
        int tier;
        boolean active;
        double base, x, y, factor, score, probability;
    }
    static final class Agenda {
        double happiness, security, hope;
        Option[] options;
        double temperature, draw, stressBefore;
        String selected;
        Option choose(long seed, double variability, double emotion, double stress) {
            stressBefore=stress;
            int tier=4;

            Option best=null;
            for (Option o:options) {
                double raw=switch(o.family) {
                    case "ocioYFamilia" -> happiness>.2 && security>-.2 ? 1.3 : .4;
                    case "productiva","recursosYHabilidades" ->
                        hope>.1 && happiness>-.2 ? 1.25 : hope<-.5 || happiness<-.5 ? .65 : 1;
                    default -> 1;
                };
                o.factor=1+emotion*(raw-1);
                o.score=o.base*o.factor;
                o.active=o.tier!=2 || o.score>=.45;
                if(o.active)tier=Math.min(tier,o.tier);
            }
            for(Option o:options) if(o.active && o.tier==tier && (best==null || o.score>best.score)) best=o;
            temperature=variability*(.18+.24*emotion*stress/100);
            double total=0;
            for(Option o:options) {
                o.probability=!o.active || o.tier!=tier ? 0 : temperature==0 ? (o==best ? 1 : 0)
                    : Math.exp((o.score-best.score)/temperature);
                total+=o.probability;
            }
            draw=new SplittableRandom(seed).nextDouble();
            double sum=0;
            Option result=best;
            for(Option o:options) {
                o.probability/=total;
                if(sum<=draw && draw<sum+o.probability) result=o;
                sum+=o.probability;
            }
            selected=result.id;
            return result;
        }
    }
}
