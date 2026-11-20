# Friedman do GWO - mesmo formato do script do professor
# l1..l7 = iteracoes das 30 rodadas de cada funcao (NC = nao convergiu = 10000)
# l1=Sphere l2=Rosenbrock l3=Rastrigin l4=Griewank l5=Schaffer F6 l6=Ackley l7=EggHolder

l1<-c(69,61,67,63,65,68,62,60,66,64,61,66,70,68,68,58,64,74,64,62,65,62,67,72,63,63,66,62,63,64)  # Sphere
l2<-c(59,64,55,68,52,63,53,61,55,54,68,63,57,49,64,77,58,64,66,57,58,79,72,59,63,56,50,60,552,55)  # Rosenbrock
l3<-c(112,112,135,91,66,154,160,87,124,64,773,60,90,54,56,132,91,68,96,75,175,432,49,73,162,79,83,68,136,72)  # Rastrigin
l4<-c(70,67,69,66,226,66,64,71,67,93,167,58,75,75,105,66,192,84,118,69,67,85,156,172,66,107,72,61,71,133)  # Griewank
l5<-c(47,527,107,91,47,29,286,1180,29,125,329,304,200,10000,644,18,53,19,789,69,18,103,95,154,74,38,23,35,55,43)  # Schaffer F6
l6<-c(72,51,47,64,10000,43,39,34,66,107,48,10000,33,59,40,35,39,52,45,136,255,35,116,46,52,77,143,73,205,41)  # Ackley
l7<-c(10000,10000,10000,1497,10000,5845,10000,8005,10000,10000,10000,10000,6441,1043,10000,10000,10000,2068,10000,10000,10000,10000,10000,10000,10000,10000,10000,10000,10000,10000)  # EggHolder

if (!require(pgirmess)) {
  install.packages('pgirmess', repos = 'https://cloud.r-project.org')
  library(pgirmess)
}

testar <-cbind(l1,l2,l3,l4,l5,l6,l7)

print(friedman.test(testar))

print(friedmanmc(testar))

png("boxplot_gwo.png", width = 900, height = 600)
boxplot(l1,l2,l3,l4,l5,l6,l7, log = 'y',
        names = 1:7, xlab = "função (1 a 7)",
        ylab = "Iterações (NC = 10000)", main = "GWO")
dev.off()