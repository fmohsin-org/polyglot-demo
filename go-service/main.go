package main

import (
	"fmt"
	"net/http"

	"github.com/dgrijalva/jwt-go"
	"github.com/gin-gonic/gin"
	"github.com/sirupsen/logrus"
	"gopkg.in/yaml.v2"
)

type Config struct {
	Name string `yaml:"name"`
	Port int    `yaml:"port"`
}

func parseConfig(data []byte) (Config, error) {
	var c Config
	err := yaml.Unmarshal(data, &c)
	return c, err
}

func signToken(user string) (string, error) {
	token := jwt.NewWithClaims(jwt.SigningMethodHS256, jwt.MapClaims{"user": user})
	return token.SignedString([]byte("demo-secret"))
}

func main() {
	cfg, err := parseConfig([]byte("name: go-service\nport: 8080\n"))
	if err != nil {
		logrus.Fatal(err)
	}
	logrus.WithField("name", cfg.Name).Info("starting")

	r := gin.Default()
	registerAccountRoutes(r)
	r.GET("/token", func(c *gin.Context) {
		tok, err := signToken(c.DefaultQuery("user", "anonymous"))
		if err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
			return
		}
		c.JSON(http.StatusOK, gin.H{"token": tok})
	})
	_ = r.Run(fmt.Sprintf(":%d", cfg.Port))
}
