using UnityEngine;

namespace Lessons.M6.Y2
{
    public class PlayerHealth : MonoBehaviour
    {
        public int maxLives = 3;

        private int lives;

        // Вызывается один раз при старте сцены
        void Start()
        {
            lives = maxLives;
        }

        // Корабль получил попадание: минус одна жизнь
        public void LoseLife()
        {
            // Уже сбитый корабль попаданий не считает
            if (lives <= 0)
            {
                return;
            }

            lives -= 1;
            Debug.Log("Осталось жизней: " + lives);

            if (lives <= 0)
            {
                Destroy(gameObject);
            }
        }
    }
}
